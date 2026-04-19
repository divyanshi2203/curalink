"""
POST /chat – main research pipeline endpoint.
"""
import asyncio
import logging
from fastapi import APIRouter, Depends, HTTPException
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.models.request_models  import ChatRequest
from app.models.response_models import (
    ChatResponse, StructuredResponse, SessionContext,
    PublicationOut, TrialOut, SourceOut,
)
from app.services.query_service           import normalize_request
from app.services.session_service         import SessionService
from app.services.retrieval.openalex      import fetch_openalex
from app.services.retrieval.pubmed        import fetch_pubmed
from app.services.retrieval.clinical_trials import fetch_trials
from app.services.pipeline.normalizer     import normalize_publications, normalize_trials
from app.services.pipeline.deduplicator   import deduplicate_publications, deduplicate_trials
from app.services.pipeline.filter         import filter_publications, filter_trials
from app.services.pipeline.ranker         import rank_publications, rank_trials
from app.services.llm.synthesizer         import synthesize
from app.config import get_settings
from app.db import get_db

router   = APIRouter()
logger   = logging.getLogger(__name__)
settings = get_settings()


@router.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest, db: AsyncIOMotorDatabase = Depends(get_db)):
    session_svc = SessionService(db)

    # ── Step 1: Load prior context ──────────────────────────────────────────
    prior_context = await session_svc.get_prior_context(req.session_id)
    await session_svc.create_or_get(req.session_id)

    # ── Step 2: Normalize request ───────────────────────────────────────────
    norm = normalize_request(req, prior_context)
    logger.info("Normalized request: disease=%s queries=%s", norm.disease, norm.search_queries)

    # ── Step 3 & 4 & 5: Parallel retrieval from all 3 sources ──────────────
    max_per = min(settings.max_retrieval_per_source, 50)
    try:
        oa_raw, pm_raw, ct_raw = await asyncio.gather(
            fetch_openalex(norm.search_queries, max_per_query=max_per),
            fetch_pubmed(norm.search_queries,   max_per_query=max_per),
            fetch_trials(norm.search_queries,    location=norm.location, max_per_query=max_per),
            return_exceptions=False,
        )
    except Exception as exc:
        logger.error("Retrieval error: %s", exc)
        oa_raw, pm_raw, ct_raw = [], [], []

    logger.info(
        "Raw retrieved: openalex=%d pubmed=%d trials=%d",
        len(oa_raw), len(pm_raw), len(ct_raw),
    )

    # ── Step 6: Normalize ───────────────────────────────────────────────────
    all_pubs   = normalize_publications(oa_raw + pm_raw)
    all_trials = normalize_trials(ct_raw)

    # ── Step 7: Deduplicate ─────────────────────────────────────────────────
    all_pubs   = deduplicate_publications(all_pubs)
    all_trials = deduplicate_trials(all_trials)

    # ── Step 8: Filter ──────────────────────────────────────────────────────
    all_pubs   = filter_publications(all_pubs,   norm.search_queries, norm.disease)
    all_trials = filter_trials(all_trials, norm.search_queries, norm.disease, norm.location)

    logger.info("After filter: pubs=%d trials=%d", len(all_pubs), len(all_trials))

    # ── Step 9: Rank ────────────────────────────────────────────────────────
    top_pubs   = rank_publications(
        all_pubs, norm.search_queries, norm.disease, top_n=settings.top_n_results
    )
    top_trials = rank_trials(
        all_trials, norm.search_queries, norm.disease, norm.location,
        top_n=max(settings.top_n_results - 2, 4),
    )

    # ── Step 10: LLM synthesis ──────────────────────────────────────────────
    history = prior_context.get("messages", [])
    llm_out = await synthesize(
        user_question=norm.user_message,
        disease=norm.disease,
        location=norm.location,
        publications=top_pubs,
        trials=top_trials,
        conversation_history=history,
    )

    # ── Step 11: Persist session ─────────────────────────────────────────────
    await session_svc.add_message(req.session_id, "user",      norm.user_message)
    await session_svc.add_message(req.session_id, "assistant", llm_out.get("conversational_answer", ""))
    await session_svc.update_context(req.session_id, {
        "disease":  norm.disease,
        "location": norm.location,
        "topic":    norm.intent_query,
    })
    await session_svc.cache_results(req.session_id, top_pubs, top_trials)

    # ── Step 12: Build response ──────────────────────────────────────────────
    structured = StructuredResponse(
        condition_overview=llm_out.get("condition_overview"),
        research_insights=llm_out.get("research_insights"),
        key_takeaway=llm_out.get("key_takeaway"),
    )

    sources = _build_sources(top_pubs, top_trials)

    return ChatResponse(
        session_id=req.session_id,
        answer=llm_out.get("conversational_answer", "Research results retrieved. See the right panel for details."),
        structured_response=structured,
        publications=[PublicationOut(**p) for p in top_pubs],
        trials=[TrialOut(**{k: v for k, v in t.items() if k != "_id"}) for t in top_trials],
        sources=sources,
        context=SessionContext(disease=norm.disease, location=norm.location),
    )


def _build_sources(pubs: list[dict], trials: list[dict]) -> list[SourceOut]:
    sources: list[SourceOut] = []
    for p in pubs[:6]:
        sources.append(SourceOut(
            title=p.get("title", ""),
            authors=p.get("authors", []),
            year=p.get("year"),
            platform=p.get("platform", ""),
            url=p.get("url"),
            snippet=(p.get("abstract") or "")[:200] or None,
        ))
    for t in trials[:4]:
        sources.append(SourceOut(
            title=t.get("title", ""),
            authors=[],
            year=None,
            platform=t.get("platform", "ClinicalTrials.gov"),
            url=t.get("url"),
            snippet=(t.get("summary") or "")[:200] or None,
        ))
    return sources
