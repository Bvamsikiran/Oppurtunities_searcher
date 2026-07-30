import os
import json
from app.services.ai.gemini_client import generate_json_response_async
from app.models.ai_models import ProfileOutput

async def generate_profile(user_input: str) -> dict:
    prompt_path = os.path.join(os.path.dirname(__file__), "../../../prompts/profile_prompt.txt")
    with open(prompt_path, "r", encoding="utf-8") as f:
        prompt_template = f.read()

    prompt = prompt_template.format(user_input=user_input)
    
    # We catch JSON decode errors as a simple retry mechanism
    for attempt in range(3):
        try:
            result_text = await generate_json_response_async(prompt, ProfileOutput)
            parsed_json = json.loads(result_text)
            # Validate with Pydantic
            ProfileOutput(**parsed_json)
            return parsed_json
        except Exception as e:
            import logging
            logging.error(f"Profile Agent attempt {attempt} failed: {e}")
            if attempt == 2:
                raise Exception(f"AI Profile Agent failed to generate valid JSON after 3 attempts. Last error: {e}")
