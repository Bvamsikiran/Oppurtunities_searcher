import os
import json
from app.services.ai.gemini_client import generate_json_response_async
from app.models.ai_models import MatchingOutput

async def match_opportunity(user_profile: dict, opportunity: dict) -> dict:
    prompt_path = os.path.join(os.path.dirname(__file__), "../../../prompts/matching_prompt.txt")
    with open(prompt_path, "r", encoding="utf-8") as f:
        prompt_template = f.read()

    # Convert dicts to strings for prompt insertion
    prompt = prompt_template.format(
        user_profile=json.dumps(user_profile, indent=2),
        opportunity=json.dumps(opportunity, indent=2)
    ) + """
    Provide a JSON response with the following keys:
    - match_score: (0-100) How well does the user fit?
    - confidence: (0-100) How confident are you in this score?
    - reason: Brief 1-2 sentence explanation of why they are a match.
    - missing_skills: Array of skills they need to learn for this.
    - advantages: Array of their strengths that give them an edge.
    - recommended_next_step: One actionable step they should take right now.
    - probability: A short string (e.g., "High", "Low", "20%", "Very Likely") estimating their chance of acceptance.
    - difficulty: A short string (e.g., "Hard", "Medium", "Easy") estimating the difficulty of the application/process.
    - time_estimate: A short string (e.g., "2-3 hours", "1 week") estimating the time required to apply or prepare.
    - action_items: Array of 2-3 specific action items to improve their chances.
    """
    
    for attempt in range(3):
        try:
            result_text = await generate_json_response_async(prompt, MatchingOutput)
            parsed_json = json.loads(result_text)
            MatchingOutput(**parsed_json)
            return parsed_json
        except Exception as e:
            if attempt == 2:
                raise Exception(f"AI Matching Agent failed for {opportunity.get('title', 'Unknown')} after 3 attempts.")
