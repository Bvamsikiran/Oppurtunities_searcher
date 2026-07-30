import os
import json
from app.services.ai.gemini_client import generate_json_response_async
from app.models.ai_models import InsightsOutput

async def generate_insights(user_profile: dict, top_matches: list) -> list:
    prompt_path = os.path.join(os.path.dirname(__file__), "../../../prompts/insights_prompt.txt")
    
    prompt = f"""
    You are a data-driven career AI. 
    Analyze these {len(top_matches)} opportunities matched to the user.
    Generate EXACTLY 3 high-impact, actionable insights based ONLY on the provided data.
    
    CRITICAL RULES:
    1. DO NOT generate generic motivational advice.
    2. EVERY insight must reference specific data points from the matches (e.g. "3 of these internships require Python", "You meet 100% of the requirements for the OpenAI fellowship", "The earliest deadline is Oct 15th for Cloudflare").
    3. Keep them under 2 sentences each.
    
    Opportunities Data:
    {json.dumps(top_matches, indent=2)}
    """
    
    for attempt in range(3):
        try:
            result_text = await generate_json_response_async(prompt, InsightsOutput)
            parsed_json = json.loads(result_text)
            InsightsOutput(**parsed_json)
            return parsed_json["insights"]
        except Exception as e:
            if attempt == 2:
                raise Exception("AI Insights Agent failed to generate valid JSON after 3 attempts.")
