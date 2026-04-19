"""
Normalizer: convert raw retrieval output into common Publication/Trial dicts.
"""


def normalize_publications(raw_list: list[dict]) -> list[dict]:
    """Ensure all publication dicts share a consistent schema."""
    normalized = []
    for item in raw_list:
        title = (item.get("title") or "").strip()
        if not title:
            continue
        normalized.append(
            {
                "title":    title,
                "abstract": (item.get("abstract") or "").strip()[:1000],
                "authors":  [a for a in (item.get("authors") or []) if a],
                "year":     item.get("year"),
                "journal":  (item.get("journal") or "").strip(),
                "platform": item.get("platform", ""),
                "url":      (item.get("url") or "").strip(),
                # will be filled in by ranker
                "rank_score": None,
            }
        )
    return normalized


def normalize_trials(raw_list: list[dict]) -> list[dict]:
    """Ensure all trial dicts share a consistent schema."""
    normalized = []
    for item in raw_list:
        title = (item.get("title") or "").strip()
        if not title:
            continue
        normalized.append(
            {
                "title":        title,
                "summary":      (item.get("summary") or "").strip()[:500],
                "status":       (item.get("status") or "").strip(),
                "eligibility":  (item.get("eligibility") or "").strip()[:500],
                "interventions": item.get("interventions") or [],
                "conditions":   item.get("conditions") or [],
                "locations":    item.get("locations") or [],
                "contact":      (item.get("contact") or "").strip(),
                "phase":        (item.get("phase") or "").strip(),
                "platform":     item.get("platform", "ClinicalTrials.gov"),
                "url":          (item.get("url") or "").strip(),
                "rank_score":   None,
            }
        )
    return normalized
