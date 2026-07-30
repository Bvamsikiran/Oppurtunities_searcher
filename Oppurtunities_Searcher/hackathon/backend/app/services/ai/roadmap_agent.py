import os
import json
from app.services.ai.gemini_client import generate_json_response
from app.models.ai_models import RoadmapOutput

def generate_roadmap(user_profile: dict, opportunity: dict) -> dict:
    prompt_path = os.path.join(os.path.dirname(__file__), "../../../prompts/roadmap_prompt.txt")
    with open(prompt_path, "r", encoding="utf-8") as f:
        prompt_template = f.read()

    prompt = prompt_template.format(
        user_profile=json.dumps(user_profile, indent=2),
        opportunity=json.dumps(opportunity, indent=2)
    )
    
    for attempt in range(3):
        try:
            result_text = generate_json_response(prompt, RoadmapOutput)
            parsed_json = json.loads(result_text)
            RoadmapOutput(**parsed_json)
            return parsed_json
        except Exception as e:
            if attempt == 2:
                raise Exception("AI Roadmap Agent failed to generate valid JSON after 3 attempts.")
