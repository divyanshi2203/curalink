"""
Filter: remove low-quality or irrelevant results.
Deterministic backend logic – no LLM.
"""
import re
import logging

logger = logging.getLogger(__name__)

_MIN_TITLE_LEN   = 10
_MIN_YEAR        = 2000   # discard very old papers unless nothing else
_JUNK_PATTERNS   = re.compile(
    r"(retracted|erratum|correction|editorial|comment on|reply to|letter to)",
    re.IGNORECASE,
)


def filter_publications(
    pubs: list[dict],
    query_terms: list[str],
    disease: str,
    min_year: int = _MIN_YEAR,
) -> list[dict]:
    """Remove clearly irrelevant or low-quality publications."""
    filtered = []
    combined_terms = " ".join(query_terms + [disease]).lower()

    for pub in pubs:
        title    = (pub.get("title") or "").strip()
        abstract = (pub.get("abstract") or "").strip()
        year     = pub.get("year") or 0

        # Must have a meaningful title
        if len(title) < _MIN_TITLE_LEN:
            continue

        # Filter out retractions, corrections, etc.
        if _JUNK_PATTERNS.search(title):
            continue

        # Must have at least a title to be useful (abstract optional)
        # Prefer recent papers – allow old ones through if pool is thin
        # (We sort/rank later so loose filter here)

        # Very weak relevance check: any query term in title or abstract
        combined_text = (title + " " + abstract).lower()
        if not any(t.lower() in combined_text for t in query_terms[:2] if len(t) > 3):
            continue

        filtered.append(pub)

    # If strict year filter removes too much, relax it
    recent   = [p for p in filtered if (p.get("year") or 0) >= min_year]
    return recent if recent else filtered


def filter_trials(
    trials: list[dict],
    query_terms: list[str],
    disease: str,
    location: str = "",
) -> list[dict]:
    """Remove clearly irrelevant trials."""
    filtered = []
    location_lower = location.lower()

    for trial in trials:
        title  = (trial.get("title") or "").strip()
        status = (trial.get("status") or "").lower()

        if len(title) < _MIN_TITLE_LEN:
            continue

        # Exclude withdrawn trials
        if "withdrawn" in status or "terminated" in status:
            continue

        filtered.append(trial)

    return filtered
