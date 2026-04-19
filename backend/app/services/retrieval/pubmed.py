"""
PubMed E-utilities retrieval service.
Docs: https://www.ncbi.nlm.nih.gov/books/NBK25501/
Free with optional API key (higher rate limits).
"""
import logging
import httpx
from app.config import get_settings

logger   = logging.getLogger(__name__)
settings = get_settings()

ESEARCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
EFETCH_URL  = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
ESUMMARY_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"


async def fetch_pubmed(queries: list[str], max_per_query: int = 25) -> list[dict]:
    """Search PubMed for each query and return normalised records."""
    results: list[dict] = []
    seen_ids: set[str]  = set()

    async with httpx.AsyncClient(timeout=30) as client:
        for q in queries:
            try:
                ids = await _esearch(client, q, max_per_query)
                new_ids = [i for i in ids if i not in seen_ids]
                seen_ids.update(new_ids)

                if new_ids:
                    records = await _esummary(client, new_ids)
                    results.extend(records)
            except Exception as exc:
                logger.warning("PubMed query '%s' failed: %s", q, exc)

    return results


async def _esearch(client: httpx.AsyncClient, query: str, retmax: int) -> list[str]:
    params = {
        "db":      "pubmed",
        "term":    query,
        "retmax":  retmax,
        "retmode": "json",
        "sort":    "relevance",
    }
    if settings.pubmed_api_key:
        params["api_key"] = settings.pubmed_api_key

    resp = await client.get(ESEARCH_URL, params=params)
    resp.raise_for_status()
    data = resp.json()
    return data.get("esearchresult", {}).get("idlist", [])


async def _esummary(client: httpx.AsyncClient, ids: list[str]) -> list[dict]:
    params = {
        "db":      "pubmed",
        "id":      ",".join(ids),
        "retmode": "json",
    }
    if settings.pubmed_api_key:
        params["api_key"] = settings.pubmed_api_key

    resp = await client.get(ESUMMARY_URL, params=params)
    resp.raise_for_status()
    data = resp.json()

    records = []
    uids    = data.get("result", {}).get("uids", [])
    for uid in uids:
        item = data["result"].get(uid)
        if not item:
            continue
        records.append(_parse_summary(uid, item))
    return records


def _parse_summary(uid: str, item: dict) -> dict:
    title   = item.get("title", "")
    authors = [a.get("name", "") for a in item.get("authors", [])[:5]]
    year_str = item.get("pubdate", "")[:4]
    year    = int(year_str) if year_str.isdigit() else None
    journal = item.get("fulljournalname") or item.get("source", "")
    url     = f"https://pubmed.ncbi.nlm.nih.gov/{uid}/"
    abstract = item.get("abstract", "")

    return {
        "title":    title,
        "abstract": abstract,
        "authors":  authors,
        "year":     year,
        "journal":  journal,
        "platform": "PubMed",
        "url":      url,
    }
