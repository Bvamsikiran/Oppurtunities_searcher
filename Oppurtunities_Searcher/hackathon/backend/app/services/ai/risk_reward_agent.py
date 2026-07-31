"""
Risk-Reward Agent
Batch-evaluates opportunities from the perspective of an Indian engineering student —
focusing on low-effort, high-reward outcomes. Returns a risk-reward score (0-100)
plus effort level, reward types, and simulated peer endorsements.
"""
import json
import logging
from typing import List, Dict, Any

from app.services.ai.gemini_client import generate_json_response_async
from app.models.ai_models import BatchRiskRewardOutput

logger = logging.getLogger(__name__)


async def generate_risk_reward_analysis(
    user_input: str,
    opportunities: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Single Gemini call that evaluates all opportunities at once.
    Returns a dict keyed by opportunity_id for O(1) merge in orchestrator.
    """
    # Trim to essentials to keep prompt short
    opps_summary = [
        {
            "id": o.get("id", ""),
            "title": o.get("title", ""),
            "organization": o.get("organization", ""),
            "type": o.get("type", ""),
            "description": (o.get("description", ""))[:250],
            "skills": o.get("skills", []),
            "tags": o.get("tags", []),
            "deadline": o.get("deadline", ""),
        }
        for o in opportunities
    ]

    prompt = f"""You are a student opportunity analyst advising engineering students in India (specifically VJIET, Hyderabad).

Your task: Evaluate each opportunity's RISK vs REWARD from the POV of a busy student who wants:
- LOW EFFORT (minimal time commitment)
- HIGH REWARD (money, certificate, experience, or free event attendance)
- LOW RISK (easy to apply, doesn't hurt GPA or time)

Student Background:
{user_input}

Opportunities:
{json.dumps(opps_summary, indent=2)}

For EACH opportunity output:
- opportunity_id: exact id from the list above
- risk_reward_score: 0–100 (100 = near-zero effort, huge reward; 0 = brutal effort, no payoff)
- effort_level: "low" (under 2 hrs total), "medium" (2–5 hrs/week), or "high" (5+ hrs/week)
- reward_types: list, each value from ["money", "experience", "certificate", "attendance_waiver"]
- stipend_amount: estimated stipend or prize (e.g. "₹7,000/month", "₹1,00,000 prize", "None")
- why_low_risk: one sentence on why this is safe/easy to attempt
- why_high_reward: one sentence on the primary tangible benefit for this student
- endorsements: generate 1-2 realistic AI-simulated endorsements from seniors or faculty. Each must have:
    - author: e.g. "4th Year Senior – CSE", "Prof. Lakshmi – T&P HOD", "3rd Year – ECE"
    - comment: realistic 1-sentence endorsement
    - verified_badge: false for seniors, true for faculty

Return a JSON object with a "results" array matching the schema exactly."""

    for attempt in range(3):
        try:
            result_text = await generate_json_response_async(prompt, BatchRiskRewardOutput)
            parsed = json.loads(result_text)
            BatchRiskRewardOutput(**parsed)  # validate
            return {r["opportunity_id"]: r for r in parsed["results"]}
        except Exception as e:
            logger.error(f"RiskRewardAgent attempt {attempt + 1} failed: {e}")
            if attempt == 2:
                logger.warning("RiskRewardAgent exhausted retries — returning empty map")
                return {}
