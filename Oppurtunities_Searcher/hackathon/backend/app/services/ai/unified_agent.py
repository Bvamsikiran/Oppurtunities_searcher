import os
import json
import logging
from typing import List, Dict, Any
from app.services.ai.gemini_client import generate_json_response_async
from app.models.ai_models import UnifiedAnalysisOutput

logger = logging.getLogger(__name__)

async def generate_unified_analysis(user_input: str, opportunities: List[Dict[str, Any]]) -> dict:
    """
    Calls Gemini to simultaneously parse the user profile and evaluate a list of opportunities.
    """
    prompt_path = os.path.join(os.path.dirname(__file__), "../../../prompts/unified_analysis_prompt.txt")
    with open(prompt_path, "r", encoding="utf-8") as f:
        prompt_template = f.read()

    # Format opportunities to string for the prompt
    opportunities_str = json.dumps(opportunities, indent=2)

    prompt = prompt_template.format(user_input=user_input, opportunities=opportunities_str)
    
    for attempt in range(3):
        try:
            result_text = await generate_json_response_async(prompt, UnifiedAnalysisOutput)
            parsed_json = json.loads(result_text)
            # Validate with Pydantic
            UnifiedAnalysisOutput(**parsed_json)
            return parsed_json
        except Exception as e:
            logger.error(f"Unified Agent attempt {attempt} failed: {e}")
            if attempt == 2:
                raise Exception(f"AI Unified Agent failed to generate valid JSON after 3 attempts. Last error: {e}")
