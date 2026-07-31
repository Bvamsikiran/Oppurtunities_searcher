"""
Fallback Guidance Agent
For each top-matched opportunity, generates a motivational "fallback plan" that
ensures students gain something even if they are rejected. Designed to reduce
application fatigue and increase participation among hesitant students.
"""
import json
import logging
from typing import List, Dict, Any

from app.services.ai.gemini_client import generate_json_response_async
from app.models.ai_models import BatchFallbackOutput

logger = logging.getLogger(__name__)


async def generate_fallback_guidance(
    user_input: str,
    top_opportunities: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Single Gemini call that generates fallback guidance for all top opportunities.
    Returns a dict keyed by opportunity_id.
    """
    opps_summary = [
        {
            "id": o.get("id", ""),
            "title": o.get("title", ""),
            "organization": o.get("organization", ""),
            "type": o.get("type", ""),
            "description": (o.get("description", ""))[:200],
        }
        for o in top_opportunities
    ]

    prompt = f"""You are a friendly student career mentor at an engineering college in India.

Many students feel overwhelmed and don't apply to opportunities because they fear rejection or wasting time.
Your job: Generate a "fallback plan" for each opportunity — reassuring guidance that shows what the student
GAINS even if they don't get selected.

Keep the tone warm, encouraging, and specific. Avoid generic phrases like "you'll learn a lot".

Student Background:
{user_input}

Top Opportunities:
{json.dumps(opps_summary, indent=2)}

For EACH opportunity produce:
- opportunity_id: exact id from the list
- key_takeaway: One concrete skill or portfolio item the student gains from JUST APPLYING (e.g. "You'll write your first structured resume", "You'll build a working prototype in 2 days")
- worst_case_learning: One positive sentence about what they learn even if fully rejected (e.g. "Even if rejected, you'll understand how industry screening works and what to improve next time")
- ten_minute_plan: Exactly 3 simple action steps the student can do RIGHT NOW in under 10 minutes total. Make them extremely specific and doable (e.g. "Open the registration link and fill your name + email — takes 2 min", "Copy your CGPA and branch from your ID card — takes 30 sec", "Take a screenshot of your best project for the portfolio section — takes 1 min")

Return a JSON object with a "results" array matching the schema exactly."""

    for attempt in range(3):
        try:
            result_text = await generate_json_response_async(prompt, BatchFallbackOutput)
            parsed = json.loads(result_text)
            BatchFallbackOutput(**parsed)  # validate
            return {r["opportunity_id"]: r for r in parsed["results"]}
        except Exception as e:
            logger.error(f"FallbackGuidanceAgent attempt {attempt + 1} failed: {e}")
            if attempt == 2:
                logger.warning("FallbackGuidanceAgent exhausted retries — returning empty map")
                return {}
