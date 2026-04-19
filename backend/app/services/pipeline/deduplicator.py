"""
Deduplicator: remove near-duplicate results.
Uses URL equality first, then fuzzy title matching.
"""
from rapidfuzz import fuzz


def deduplicate_publications(pubs: list[dict], threshold: int = 88) -> list[dict]:
    seen_urls:   set[str] = set()
    seen_titles: list[str] = []
    unique: list[dict] = []

    for pub in pubs:
        url   = (pub.get("url") or "").strip().rstrip("/")
        title = (pub.get("title") or "").strip().lower()

        # URL deduplicate
        if url and url in seen_urls:
            continue
        if url:
            seen_urls.add(url)

        # Title fuzzy deduplicate
        is_dup = any(
            fuzz.ratio(title, t) >= threshold
            for t in seen_titles
        )
        if is_dup:
            continue

        seen_titles.append(title)
        unique.append(pub)

    return unique


def deduplicate_trials(trials: list[dict], threshold: int = 88) -> list[dict]:
    seen_urls:   set[str] = set()
    seen_titles: list[str] = []
    unique: list[dict] = []

    for trial in trials:
        url   = (trial.get("url") or "").strip().rstrip("/")
        title = (trial.get("title") or "").strip().lower()

        if url and url in seen_urls:
            continue
        if url:
            seen_urls.add(url)

        is_dup = any(
            fuzz.ratio(title, t) >= threshold
            for t in seen_titles
        )
        if is_dup:
            continue

        seen_titles.append(title)
        unique.append(trial)

    return unique
