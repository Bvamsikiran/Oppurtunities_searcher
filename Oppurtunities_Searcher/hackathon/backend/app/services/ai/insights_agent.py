import json
import logging
from app.services.ai.featherless_client import featherless_json_async

logger = logging.getLogger(__name__)

INSIGHTS_SYSTEM_PROMPT = """You are a senior student mentor at VNR VJIET giving career advice to a junior.
Generate exactly 5 sharp, data-driven insights. Each must:
- Reference a specific opportunity name, score, or skill from the data
- Highlight low-effort/high-reward angle, stipend/prize, or remote eligibility where present
- Be max 2 sentences
- Sound like advice from a peer who got selected, not generic career advice
Return JSON: {"insights": ["...", "...", "...", "...", "..."]}"""

async def generate_insights(user_profile: dict, top_matches: list) -> list:
    # Trim matches to reduce token count
    slim_matches = []
    for m in top_matches[:6]:
        slim_matches.append({
            "title": m.get("title"),
            "organization": m.get("organization"),
            "match_score": m.get("match_score"),
            "probability": m.get("probability"),
            "difficulty": m.get("difficulty"),
            "reason": m.get("reason", "")[:150]
        })

    user_prompt = f"""Profile: {json.dumps(user_profile, indent=2)}

Top matches: {json.dumps(slim_matches, indent=2)}

Give 5 personalised peer-mentor insights."""

    try:
        result_text = await featherless_json_async(INSIGHTS_SYSTEM_PROMPT, user_prompt)
        parsed = json.loads(result_text)
        return parsed.get("insights", _fallback_insights(top_matches))
    except Exception as e:
        logger.error(f"Insights generation failed: {e}")
        return _fallback_insights(top_matches)


def _fallback_insights(top_matches: list) -> list:
    titles = [m.get("title", "an opportunity") for m in top_matches[:5]]
    high_prob = [m for m in top_matches if m.get("probability") == "High"]
    easy = [m for m in top_matches if m.get("difficulty") == "Easy"]
    return [
        f"You have {len(top_matches)} matched opportunities — apply to the top 3 this week to maximise your chances before deadlines close.",
        f"'{titles[0]}' is your strongest match — start here as it aligns directly with your stated skills.",
        f"{len(high_prob)} of your matches have High selection probability — these are your best bets for a quick win.",
        f"'{easy[0].get('title', titles[-1])}' has low difficulty — a fast application here builds confidence and your track record." if easy else f"Focus on remote opportunities first — they have no attendance cost and can be done alongside college.",
        "Add measurable impact metrics to your resume (e.g., 'built X, used by Y users') before applying — it dramatically improves shortlisting rates."
    ]
