"""
Ranker: score and sort publications and trials using weighted heuristics.
Weights:
  Publications:  query_relevance 40 | disease_match 20 | recency 15 | source_quality 15 | completeness 10
  Trials:        query_relevance 35 | status_boost 25  | location_match 20 | phase_boost 10 | completeness 10
"""
import math
import re
import logging
from rapidfuzz import fuzz

logger = logging.getLogger(__name__)

_CURRENT_YEAR = 2025

_HIGH_QUALITY_JOURNALS = {
    "nature", "science", "cell", "lancet", "nejm", "jama",
    "new england journal of medicine", "bmj", "annals of internal medicine",
    "nature medicine", "nature communications", "plos medicine",
}


# ─── Publications ──────────────────────────────────────────────────────────────

def rank_publications(
    pubs: list[dict],
    query_terms: list[str],
    disease: str,
    top_n: int = 8,
) -> list[dict]:
    scored = []
    for pub in pubs:
        score = _score_publication(pub, query_terms, disease)
        pub["rank_score"] = round(score, 4)
        scored.append(pub)

    scored.sort(key=lambda p: p["rank_score"], reverse=True)
    return scored[:top_n]


def _score_publication(pub: dict, query_terms: list[str], disease: str) -> float:
    title    = (pub.get("title") or "").lower()
    abstract = (pub.get("abstract") or "").lower()
    journal  = (pub.get("journal") or "").lower()
    year     = pub.get("year") or 0
    text     = title + " " + abstract

    # 1. Query relevance (40%)
    q_score = max(
        (fuzz.partial_ratio(qt.lower(), text) / 100 for qt in query_terms),
        default=0,
    )
    relevance = q_score * 0.40

    # 2. Disease match (20%)
    d_score = fuzz.partial_ratio(disease.lower(), text) / 100 if disease else 0
    disease_match = d_score * 0.20

    # 3. Recency (15%) – sigmoid decay
    if year:
        age     = max(0, _CURRENT_YEAR - int(year))
        recency = (1 / (1 + math.exp(0.4 * (age - 5)))) * 0.15
    else:
        recency = 0

    # 4. Source quality (15%)
    if any(j in journal for j in _HIGH_QUALITY_JOURNALS):
        source_q = 0.15
    elif journal:
        source_q = 0.08
    else:
        source_q = 0.04

    # 5. Completeness (10%)
    has_abstract = bool(abstract.strip())
    has_authors  = bool(pub.get("authors"))
    has_year     = bool(year)
    has_url      = bool(pub.get("url"))
    completeness = (has_abstract + has_authors + has_year + has_url) / 4 * 0.10

    return relevance + disease_match + recency + source_q + completeness


# ─── Trials ────────────────────────────────────────────────────────────────────

_PHASE_RANK = {"phase 3": 1.0, "phase 2": 0.75, "phase 4": 0.9, "phase 1": 0.5, "": 0.3}

_RECRUITING_STATUSES = {
    "recruiting": 1.0,
    "active, not recruiting": 0.7,
    "not yet recruiting": 0.5,
    "completed": 0.4,
    "enrolling by invitation": 0.6,
}


def rank_trials(
    trials: list[dict],
    query_terms: list[str],
    disease: str,
    location: str = "",
    top_n: int = 6,
) -> list[dict]:
    scored = []
    for trial in trials:
        score = _score_trial(trial, query_terms, disease, location)
        trial["rank_score"] = round(score, 4)
        scored.append(trial)

    scored.sort(key=lambda t: t["rank_score"], reverse=True)
    return scored[:top_n]


def _score_trial(trial: dict, query_terms: list[str], disease: str, location: str) -> float:
    title   = (trial.get("title") or "").lower()
    summary = (trial.get("summary") or "").lower()
    status  = (trial.get("status") or "").lower()
    phase   = (trial.get("phase") or "").lower()
    locs    = " ".join(trial.get("locations") or []).lower()
    text    = title + " " + summary

    # 1. Query relevance (35%)
    q_score = max(
        (fuzz.partial_ratio(qt.lower(), text) / 100 for qt in query_terms),
        default=0,
    )
    relevance = q_score * 0.35

    # 2. Status boost (25%)
    status_score = next(
        (v for k, v in _RECRUITING_STATUSES.items() if k in status),
        0.2,
    )
    status_boost = status_score * 0.25

    # 3. Location match (20%)
    if location and locs:
        loc_score = fuzz.partial_ratio(location.lower(), locs) / 100
    else:
        loc_score = 0.5  # neutral if no location specified
    location_match = loc_score * 0.20

    # 4. Phase boost (10%)
    phase_key = next((k for k in _PHASE_RANK if k in phase), "")
    phase_boost = _PHASE_RANK.get(phase_key, 0.3) * 0.10

    # 5. Completeness (10%)
    has_summary  = bool(summary.strip())
    has_locs     = bool(locs.strip())
    has_contact  = bool(trial.get("contact"))
    has_url      = bool(trial.get("url"))
    completeness = (has_summary + has_locs + has_contact + has_url) / 4 * 0.10

    return relevance + status_boost + location_match + phase_boost + completeness
