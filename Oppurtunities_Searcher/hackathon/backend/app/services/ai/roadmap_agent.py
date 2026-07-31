import os
import json
import logging
from app.services.ai.featherless_client import featherless_json
from app.services.ai.gemini_client import generate_json_response
from app.models.ai_models import RoadmapOutput

logger = logging.getLogger(__name__)

def generate_roadmap(user_profile: dict, opportunity: dict) -> dict:
    prompt_path = os.path.join(os.path.dirname(__file__), "../../../prompts/roadmap_prompt.txt")
    with open(prompt_path, "r", encoding="utf-8") as f:
        prompt_template = f.read()

    system_prompt = "You are an expert career coach. Return ONLY valid JSON, no markdown."
    user_prompt = prompt_template.format(
        user_profile=json.dumps(user_profile, indent=2),
        opportunity=json.dumps(opportunity, indent=2)
    )

    for attempt in range(3):
        try:
            result_text = featherless_json(system_prompt, user_prompt)
            parsed_json = json.loads(result_text)
            RoadmapOutput(**parsed_json)
            return parsed_json
        except Exception as e:
            logger.warning(f"Featherless roadmap attempt {attempt+1} failed: {e}. Trying Gemini...")
            try:
                full_prompt = f"{system_prompt}\n\n{user_prompt}"
                result_text = generate_json_response(full_prompt, RoadmapOutput)
                parsed_json = json.loads(result_text)
                RoadmapOutput(**parsed_json)
                return parsed_json
            except Exception as e2:
                logger.error(f"Gemini roadmap attempt {attempt+1} failed: {e2}")
                if attempt == 2:
                    opp_title = opportunity.get("title", "this opportunity")
                    return {
                        "timeline": [
                            {
                                "task": "Research the opportunity in depth",
                                "priority": "High",
                                "estimated_time": "1 hour",
                                "details": f"Read the full requirements for {opp_title}. Note the eligibility criteria, required documents, and evaluation criteria. Make a checklist."
                            },
                            {
                                "task": "Tailor your resume for this application",
                                "priority": "High",
                                "estimated_time": "2 hours",
                                "details": f"Highlight skills directly relevant to {opp_title}. Add metrics to your project descriptions (e.g., 'reduced load time by 40%'). Keep it to 1 page."
                            },
                            {
                                "task": "Write or refine your Statement of Purpose / Cover Letter",
                                "priority": "High",
                                "estimated_time": "3 hours",
                                "details": f"Explain why you want to apply to {opp_title} specifically. Connect your past experience to their stated goals. Avoid generic phrases."
                            },
                            {
                                "task": "Gather required documents",
                                "priority": "Medium",
                                "estimated_time": "1 hour",
                                "details": "Collect your latest transcript, ID proof, college certificate, and any other required attachments. Ensure they are in the required format (PDF, size limits)."
                            },
                            {
                                "task": "Get a peer review of your application",
                                "priority": "Medium",
                                "estimated_time": "1 day",
                                "details": "Ask a senior student or faculty member to review your resume and SOP. Incorporate their feedback before final submission."
                            },
                            {
                                "task": "Submit your application",
                                "priority": "High",
                                "estimated_time": "30 mins",
                                "details": "Double-check all fields are filled, attachments are uploaded correctly, and the email/form submission goes through. Screenshot the confirmation page as proof."
                            }
                        ]
                    }
