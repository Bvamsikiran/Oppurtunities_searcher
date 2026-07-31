import json
import logging
from app.services.ai.featherless_client import featherless_json_async
from app.services.ai.gemini_client import generate_json_response_async
from app.models.ai_models import InsightsOutput

logger = logging.getLogger(__name__)

async def generate_insights(user_profile: dict, top_matches: list) -> list:
    system_prompt = """You are a data-driven career AI for VNR VJIET engineering students in Hyderabad, India.
Generate EXACTLY 5-7 high-impact, personalized insights based ONLY on the provided data.

RULES:
1. Every insight MUST reference specific data points: opportunity names, deadlines, skills, or scores.
2. No generic motivation. Be specific and actionable.
3. Each insight: 2 sentences max.
4. Return JSON: {"insights": ["...", "...", ...]}"""

    user_prompt = f"""User Profile:
{json.dumps(user_profile, indent=2)}

Top Matched Opportunities:
{json.dumps(top_matches, indent=2)}

Generate 5-7 personalized insights."""

    for attempt in range(3):
        try:
            result_text = await featherless_json_async(system_prompt, user_prompt)
            parsed = json.loads(result_text)
            InsightsOutput(**parsed)
            return parsed["insights"]
        except Exception as e:
            logger.warning(f"Featherless insights attempt {attempt+1} failed: {e}. Trying Gemini...")
            try:
                prompt = f"{system_prompt}\n\n{user_prompt}"
                result_text = await generate_json_response_async(prompt, InsightsOutput)
                parsed = json.loads(result_text)
                InsightsOutput(**parsed)
                return parsed["insights"]
            except Exception as e2:
                logger.error(f"Gemini insights attempt {attempt+1} failed: {e2}")
                if attempt == 2:
                    titles = [m.get('title', 'opportunity') for m in top_matches[:3]]
                    return [
                        f"Your profile shows strong alignment with {titles[0] if titles else 'the top opportunities'}.",
                        f"You have {len(top_matches)} opportunities matched to your profile — prioritize by deadline.",
                        f"Focus on the highest match-score opportunities first to maximize your acceptance chances.",
                        "Polish your resume with measurable impact metrics before applying.",
                        "Start with the lowest-effort, highest-reward opportunities to build momentum."
                    ]
