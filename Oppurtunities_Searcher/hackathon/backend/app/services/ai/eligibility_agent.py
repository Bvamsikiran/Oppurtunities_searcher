import json
import logging
from typing import Dict, Any, List
from pydantic import BaseModel
from app.services.ai.gemini_client import generate_json_response_async

logger = logging.getLogger(__name__)

class EligibilityCheck(BaseModel):
    is_eligible: bool
    reason: str

async def check_eligibility(user_profile: dict, opportunity: dict) -> bool:
    """
    Checks if a user is fundamentally eligible for an opportunity.
    Returns True if eligible, False otherwise.
    """
    prompt = f"""
    You are an expert career agent. Check if the user is fundamentally eligible for this opportunity.
    Do NOT evaluate how good of a match they are. Only evaluate if they meet the hard constraints (e.g. they are a student if required, they are female if it's a women-only grant).
    If there is not enough information to explicitly disqualify them, assume they are eligible.
    
    User Profile Context:
    Summary: {user_profile.get('summary', '')}
    Strengths: {', '.join(user_profile.get('strengths', []))}
    
    Opportunity:
    Title: {opportunity.get('title')}
    Requirements: {opportunity.get('requirements')}
    Category: {opportunity.get('category')}
    """

    try:
        result_text = await generate_json_response_async(prompt, EligibilityCheck)
        parsed_json = json.loads(result_text)
        return parsed_json.get("is_eligible", True)
    except Exception as e:
        logger.error(f"Eligibility check failed for {opportunity.get('id')}: {e}")
        # Default to True so we don't accidentally drop valid ops on error
        return True
