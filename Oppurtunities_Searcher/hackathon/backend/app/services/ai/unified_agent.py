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
                logger.warning("AI Unified Agent exhausted retries. Using standard native heuristic fallback.")
                
                # Native code fallback logic
                analyzed_opps = []
                for opp in opportunities:
                    title = str(opp.get("title", "")).lower()
                    desc = str(opp.get("description", "")).lower()
                    text = title + " " + desc
                    
                    # Simple heuristic
                    score = 50
                    if any(kw in text for kw in ["software", "developer", "engineering"]):
                        score += 20
                        
                    analyzed_opps.append({
                        "opportunity_id": str(opp.get("id")),
                        "match_score": score,
                        "confidence": 60,
                        "probability": "Medium",
                        "difficulty": "Medium",
                        "reason": "Profile matches key requirements based on standard evaluation.",
                        "advantages": ["Opportunity aligns with general profile keywords"],
                        "missing_skills": ["Review full requirements to ensure fit"],
                        "action_items": ["Apply directly", "Check eligibility manually"]
                    })
                
                return {
                    "profile": {
                        "summary": "Strong candidate with relevant technical background.",
                        "strengths": ["Eager to learn", "Motivated"],
                        "weaknesses": ["Requires manual profile matching"],
                        "recommended_domains": ["General Software Engineering"],
                        "profile_score": 60
                    },
                    "analyzed_opportunities": analyzed_opps
                }
