"""
Query understanding and expansion service.
Normalizes incoming requests and generates search query variants.
No LLM needed here – deterministic rule-based expansion.
"""
import re
import logging
from app.models.request_models import ChatRequest, NormalizedRequest

logger = logging.getLogger(__name__)

# Common medical abbreviations / synonyms for expansion
_SYNONYMS: dict[str, list[str]] = {
    "lung cancer":       ["non-small cell lung cancer", "NSCLC", "lung carcinoma"],
    "diabetes":          ["diabetes mellitus", "type 2 diabetes", "T2DM"],
    "parkinson":         ["Parkinson's disease", "PD", "Parkinsonism"],
    "alzheimer":         ["Alzheimer's disease", "AD", "dementia"],
    "heart disease":     ["cardiovascular disease", "coronary artery disease", "CAD"],
    "breast cancer":     ["breast carcinoma", "mammary cancer"],
    "depression":        ["major depressive disorder", "MDD", "clinical depression"],
    "hypertension":      ["high blood pressure", "arterial hypertension"],
    "covid":             ["COVID-19", "SARS-CoV-2", "coronavirus"],
    "ms":                ["multiple sclerosis"],
    "als":               ["amyotrophic lateral sclerosis", "Lou Gehrig's disease"],
}


def _enrich_with_synonyms(term: str) -> list[str]:
    term_lower = term.lower()
    for key, syns in _SYNONYMS.items():
        if key in term_lower:
            return syns[:2]  # add up to 2 synonyms
    return []


def normalize_request(req: ChatRequest, prior_context: dict) -> NormalizedRequest:
    """Convert raw ChatRequest into a NormalizedRequest used by the pipeline."""
    prior_ctx = prior_context.get("context", {})

    # Disease: prefer explicit field, fall back to session context
    disease = (req.disease or "").strip()
    if not disease:
        disease = prior_ctx.get("disease", "")

    # Location: same fallback
    location = (req.location or "").strip()
    if not location:
        location = prior_ctx.get("location", "")

    # Intent query: explicit query > message
    intent = (req.query or req.message or "").strip()

    # Build search queries
    queries = _expand_queries(intent, disease, location)

    return NormalizedRequest(
        session_id=req.session_id,
        user_message=req.message,
        disease=disease,
        intent_query=intent,
        location=location,
        prior_context=prior_context,
        is_followup=req.is_followup,
        search_queries=queries,
    )


def _expand_queries(intent: str, disease: str, location: str) -> list[str]:
    """Generate 3–6 focused search variants without over-expanding."""
    queries: list[str] = []

    # 1. Raw intent
    if intent:
        queries.append(intent)

    # 2. Intent + disease
    if intent and disease and disease.lower() not in intent.lower():
        queries.append(f"{intent} {disease}")

    # 3. Disease alone
    if disease and disease not in queries:
        queries.append(disease)

    # 4. "treatment" variants
    if disease and "treatment" not in intent.lower() and "therapy" not in intent.lower():
        queries.append(f"treatment {disease}")

    # 5. Clinical trial variant
    if disease:
        queries.append(f"clinical trial {disease}")
    elif intent:
        queries.append(f"clinical trial {intent}")

    # 6. Synonym expansion (add one extra variant)
    synonyms = _enrich_with_synonyms(disease or intent)
    if synonyms:
        queries.append(f"{intent} {synonyms[0]}" if intent else synonyms[0])

    # Deduplicate and clean
    seen: set[str] = set()
    result: list[str] = []
    for q in queries:
        q = re.sub(r"\s+", " ", q).strip()
        if q and q.lower() not in seen:
            seen.add(q.lower())
            result.append(q)

    return result[:6]
