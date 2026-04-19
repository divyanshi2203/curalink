"""
ClinicalTrials.gov v2 API retrieval service.
Docs: https://clinicaltrials.gov/data-api/api
Completely free, no key required.
"""
import logging
import httpx

logger = logging.getLogger(__name__)

CT_BASE = "https://clinicaltrials.gov/api/v2/studies"


async def fetch_trials(
    queries: list[str],
    location: str = "",
    max_per_query: int = 30,
) -> list[dict]:
    """Retrieve clinical trials for each query, optionally filtered by location."""
    results:  list[dict] = []
    seen_ids: set[str]   = set()

    async with httpx.AsyncClient(timeout=30) as client:
        for q in queries[:3]:  # limit to top 3 queries to avoid noise
            try:
                records = await _query_ct(client, q, location, max_per_query)
                for r in records:
                    nct_id = r.get("_id", "")
                    if nct_id and nct_id not in seen_ids:
                        seen_ids.add(nct_id)
                        results.append(r)
            except Exception as exc:
                logger.warning("ClinicalTrials query '%s' failed: %s", q, exc)

    return results


async def _query_ct(
    client: httpx.AsyncClient,
    query: str,
    location: str,
    page_size: int,
) -> list[dict]:
    params: dict = {
        "query.term":     query,
        "pageSize":       page_size,
        "format":         "json",
        "fields":         (
            "NCTId,BriefTitle,BriefSummary,OverallStatus,Phase,"
            "EligibilityCriteria,InterventionName,Condition,"
            "LocationCity,LocationCountry,LocationFacility,"
            "CentralContactName,CentralContactPhone,CentralContactEMail"
        ),
    }
    if location:
        params["query.locn"] = location

    resp = await client.get(CT_BASE, params=params)
    resp.raise_for_status()
    data = resp.json()

    records = []
    for study in data.get("studies", []):
        parsed = _parse_study(study)
        if parsed:
            records.append(parsed)
    return records


def _parse_study(study: dict) -> dict | None:
    proto = study.get("protocolSection", {})
    id_mod     = proto.get("identificationModule", {})
    status_mod = proto.get("statusModule", {})
    desc_mod   = proto.get("descriptionModule", {})
    elig_mod   = proto.get("eligibilityModule", {})
    arms_mod   = proto.get("armsInterventionsModule", {})
    contacts_mod = proto.get("contactsLocationsModule", {})
    design_mod = proto.get("designModule", {})
    cond_mod   = proto.get("conditionsModule", {})

    nct_id = id_mod.get("nctId", "")
    title  = id_mod.get("briefTitle") or id_mod.get("officialTitle") or ""
    if not title:
        return None

    summary     = desc_mod.get("briefSummary", "")
    status      = status_mod.get("overallStatus", "")
    eligibility = elig_mod.get("eligibilityCriteria", "")[:600]
    phase       = " / ".join(design_mod.get("phases", []))

    # Interventions
    interventions = [
        i.get("name", "")
        for i in arms_mod.get("interventions", [])[:4]
        if i.get("name")
    ]

    # Conditions
    conditions = cond_mod.get("conditions", [])[:4]

    # Locations
    locations = []
    for loc in contacts_mod.get("locations", [])[:5]:
        city    = loc.get("city", "")
        country = loc.get("country", "")
        if city or country:
            locations.append(f"{city}, {country}".strip(", "))

    # Contact
    central = contacts_mod.get("centralContacts", [])
    contact = ""
    if central:
        c = central[0]
        parts = [c.get("name", ""), c.get("phone", ""), c.get("email", "")]
        contact = " | ".join(p for p in parts if p)

    url = f"https://clinicaltrials.gov/study/{nct_id}" if nct_id else ""

    return {
        "_id":          nct_id,
        "title":        title,
        "summary":      summary[:500],
        "status":       status,
        "eligibility":  eligibility,
        "interventions": interventions,
        "conditions":   conditions,
        "locations":    locations,
        "contact":      contact,
        "phase":        phase,
        "platform":     "ClinicalTrials.gov",
        "url":          url,
    }
