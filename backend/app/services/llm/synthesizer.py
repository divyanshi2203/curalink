"""
LLM Synthesizer – uses Ollama (local open-source model) to generate
structured, evidence-grounded responses from the ranked evidence pool.

Model priority: OLLAMA_MODEL env var (default: llama3.2)
Falls back to a template-based response if Ollama is unavailable.
"""
import logging
import json
import httpx
from app.config import get_settings

logger   = logging.getLogger(__name__)
settings = get_settings()


SYSTEM_PROMPT = """You are CuraLink, an AI medical research assistant.
Your job is to synthesize peer-reviewed publications and clinical trial data into structured, evidence-based answers.

Rules you must follow:
1. Answer ONLY using the provided evidence. Do not add external knowledge.
2. Do not provide personal medical advice or diagnose conditions.
3. Mention uncertainty clearly when evidence is limited.
4. Stay informational, research-oriented, and objective.
5. Do not claim to be a doctor or medical professional.
6. Format your response as valid JSON with these exact keys:
   - condition_overview: (string) 2-3 sentence contextual explanation of the disease/topic
   - research_insights: (string) concise synthesis of the top findings from publications (markdown ok)
   - key_takeaway: (string) 1-2 sentence plain-language summary of what matters most
   - conversational_answer: (string) natural answer to the user's question
"""


def _build_evidence_block(pubs: list[dict], trials: list[dict]) -> str:
    lines = ["=== TOP PUBLICATIONS ==="]
    for i, p in enumerate(pubs[:5], 1):
        lines.append(
            f"{i}. [{p.get('platform','')}] {p.get('title','')} "
            f"({p.get('year','')}, {p.get('journal','')}) — "
            f"{(p.get('abstract') or '')[:300]}"
        )

    lines.append("\n=== TOP CLINICAL TRIALS ===")
    for i, t in enumerate(trials[:4], 1):
        lines.append(
            f"{i}. {t.get('title','')} | Status: {t.get('status','')} | "
            f"Phase: {t.get('phase','')} | Locations: {', '.join((t.get('locations') or [])[:2])}"
        )

    return "\n".join(lines)


async def synthesize(
    user_question: str,
    disease: str,
    location: str,
    publications: list[dict],
    trials: list[dict],
    conversation_history: list[dict],
) -> dict:
    """
    Call Ollama to generate a structured response.
    Returns a dict with keys: condition_overview, research_insights,
    key_takeaway, conversational_answer.
    """
    evidence = _build_evidence_block(publications, trials)

    # Build conversation context (last 3 turns)
    history_text = ""
    for msg in conversation_history[-6:]:
        role    = msg.get("role", "user")
        content = (msg.get("content") or "")[:300]
        history_text += f"{role.upper()}: {content}\n"

    user_prompt = f"""CONVERSATION HISTORY:
{history_text or "(first turn)"}

CURRENT QUESTION: {user_question}
DISEASE CONTEXT: {disease or "not specified"}
LOCATION CONTEXT: {location or "not specified"}

EVIDENCE:
{evidence}

Based solely on the evidence above, provide a structured JSON response."""

    try:
        return await _call_ollama(user_prompt)
    except Exception as exc:
        logger.warning("Ollama synthesis failed: %s — using fallback", exc)
        return _fallback_response(user_question, publications, trials)


async def _call_ollama(user_prompt: str) -> dict:
    payload = {
        "model": "llama-3.1-8b-instant",
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.3,
        "max_tokens": 1024,
    }

    headers = {
        "Authorization": f"Bearer {settings.groq_api_key}",
        "Content-Type": "application/json",
    }

    async with httpx.AsyncClient(timeout=90) as client:
        resp = await client.post(
            "https://api.groq.com/openai/v1/chat/completions",
            json=payload,
            headers=headers,
        )
        resp.raise_for_status()
        data = resp.json()

        content = data["choices"][0]["message"]["content"]
        return _parse_llm_json(content)


def _parse_llm_json(content: str) -> dict:
    """Try to extract JSON from LLM output (handles markdown code blocks)."""
    # Strip markdown code fences
    text = content.strip()
    if text.startswith("```"):
        text = text.split("```", 2)[-1] if text.count("```") >= 2 else text
        text = text.replace("json\n", "").replace("```", "").strip()

    try:
        parsed = json.loads(text)
        return {
            "condition_overview":   parsed.get("condition_overview", ""),
            "research_insights":    parsed.get("research_insights", ""),
            "key_takeaway":         parsed.get("key_takeaway", ""),
            "conversational_answer": parsed.get("conversational_answer", text[:500]),
        }
    except json.JSONDecodeError:
        # Return raw content as conversational answer
        return {
            "condition_overview":   "",
            "research_insights":    content[:800],
            "key_takeaway":         "",
            "conversational_answer": content[:600],
        }


def _fallback_response(question: str, pubs: list[dict], trials: list[dict]) -> dict:
    """Template-based fallback when Ollama is unavailable."""
    pub_titles   = [p.get("title", "") for p in pubs[:3]]
    trial_titles = [t.get("title", "") for t in trials[:2]]

    overview = f"Here are the research findings related to your query: '{question}'."
    insights = "**Top publications found:**\n" + "\n".join(
        f"- {t}" for t in pub_titles
    ) if pub_titles else "No publications could be retrieved for this query."

    trial_note = (
        f"\n\n**Clinical trials identified:** {', '.join(trial_titles[:2])}"
        if trial_titles else ""
    )

    answer = overview + "\n\n" + insights + trial_note

    return {
        "condition_overview":   overview,
        "research_insights":    insights,
        "key_takeaway":         f"Found {len(pubs)} publications and {len(trials)} trials. Review the results panel for details.",
        "conversational_answer": answer,
    }
