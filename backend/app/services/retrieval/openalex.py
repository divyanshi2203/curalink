"""
OpenAlex retrieval service.
Docs: https://docs.openalex.org/
Free, no key required. Polite pool with email param.
"""
import logging
import httpx
from app.config import get_settings

logger   = logging.getLogger(__name__)
settings = get_settings()

OPENALEX_BASE = "https://api.openalex.org"


async def fetch_openalex(queries: list[str], max_per_query: int = 25) -> list[dict]:
    """
    Run each search query against OpenAlex /works endpoint.
    Returns a list of raw normalised dicts.
    """
    results: list[dict] = []
    params_base = {
        "mailto":    settings.openalex_email,
        "per-page":  min(max_per_query, 50),
        "select":    "id,title,abstract_inverted_index,authorships,publication_year,primary_location,doi",
    }

    async with httpx.AsyncClient(timeout=30) as client:
        for q in queries:
            try:
                resp = await client.get(
                    f"{OPENALEX_BASE}/works",
                    params={**params_base, "search": q},
                )
                resp.raise_for_status()
                data = resp.json()
                for work in data.get("results", []):
                    results.append(_parse_work(work))
            except Exception as exc:
                logger.warning("OpenAlex query '%s' failed: %s", q, exc)

    return results


def _parse_work(work: dict) -> dict:
    title    = work.get("title") or ""
    abstract = _reconstruct_abstract(work.get("abstract_inverted_index") or {})
    authors  = [
        a.get("author", {}).get("display_name", "")
        for a in (work.get("authorships") or [])
        if a.get("author", {}).get("display_name")
    ]
    year     = work.get("publication_year")
    loc      = work.get("primary_location") or {}
    source   = loc.get("source") or {}
    journal  = source.get("display_name") or ""
    doi      = work.get("doi") or ""
    url      = f"https://doi.org/{doi.lstrip('https://doi.org/')}" if doi else (
        work.get("id") or ""
    )

    return {
        "title":    title,
        "abstract": abstract,
        "authors":  authors[:5],
        "year":     year,
        "journal":  journal,
        "platform": "OpenAlex",
        "url":      url,
    }


def _reconstruct_abstract(inv_index: dict) -> str:
    """Reconstruct abstract text from OpenAlex inverted index format."""
    if not inv_index:
        return ""
    positions: list[tuple[int, str]] = []
    for word, idxs in inv_index.items():
        for i in idxs:
            positions.append((i, word))
    positions.sort(key=lambda x: x[0])
    return " ".join(w for _, w in positions)[:1500]
