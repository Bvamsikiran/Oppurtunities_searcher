import os
import json
import logging
from typing import List, Dict, Any
from app.services.ai.featherless_client import featherless_json_async

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a senior career advisor and mentor for VNR VJIET engineering students in Hyderabad, India.

DOMAIN: STRICTLY engineering, CS, and tech-adjacent only (software, AI/ML, web, cloud, IoT, electronics, embedded systems, open-source, hackathons, research, tech fellowships, govt STEM schemes, startup funding).

PERSONA: Respond like a senior student or lecturer who has inside knowledge — direct, data-driven, no fluff.

TASK:
1. Parse the user profile into structured fields.
2. Score EVERY opportunity. For each:
   - match_score: 0-100 alignment with user skills/goals
   - confidence: how sure you are (0-100)
   - probability: "High" | "Medium" | "Low" (likelihood of selection)
   - difficulty: "Easy" | "Medium" | "Hard"
   - reason: 2 sentences — cite SPECIFIC skills from the user's input and why this opportunity rewards them
   - advantages: 2-3 specific edges this student has (reference their skills/year/college)
   - missing_skills: 1-2 gaps (be specific, not generic)
   - action_items: 2-3 immediate concrete steps (not generic advice)

RULES:
- NEVER invent opportunities not in the list.
- Highlight stipend/prize money, remote eligibility, low-effort-high-reward angle.
- Skip clearly ineligible opportunities (wrong domain, wrong year) — set match_score: 0.
- Return ONLY valid JSON. No markdown. No explanation."""

async def generate_unified_analysis(user_input: str, opportunities: List[Dict[str, Any]]) -> dict:
    trimmed_opps = []
    for o in opportunities:
        desc = str(o.get("description", ""))
        trimmed_opps.append({
            "id": o.get("id"),
            "title": o.get("title"),
            "organization": o.get("organization"),
            "description": desc[:250] if len(desc) > 250 else desc,
            "tags": o.get("tags", [])[:5],
            "source": o.get("source", "")
        })

    user_prompt = f"""STUDENT PROFILE:
{user_input}

OPPORTUNITIES TO EVALUATE ({len(trimmed_opps)} total):
{json.dumps(trimmed_opps, indent=2)}

Return JSON:
{{
  "profile": {{
    "summary": "string",
    "strengths": ["string"],
    "weaknesses": ["string"],
    "recommended_domains": ["string"],
    "profile_score": 0-100
  }},
  "analyzed_opportunities": [
    {{
      "opportunity_id": "string",
      "match_score": 0-100,
      "confidence": 0-100,
      "probability": "High|Medium|Low",
      "difficulty": "Easy|Medium|Hard",
      "reason": "2 sentences citing specific user skills",
      "advantages": ["specific edge 1", "specific edge 2"],
      "missing_skills": ["gap 1"],
      "action_items": ["step 1", "step 2", "step 3"]
    }}
  ]
}}"""

    try:
        result_text = await featherless_json_async(SYSTEM_PROMPT, user_prompt)
        parsed_json = json.loads(result_text)
        return parsed_json
    except Exception as e:
        logger.error(f"Featherless unified analysis failed: {e}. Using heuristic fallback.")
        return _heuristic_fallback(user_input, opportunities)


def _heuristic_fallback(user_input: str, opportunities: List[Dict[str, Any]]) -> dict:
    user_lower = user_input.lower()
    analyzed_opps = []
    for opp in opportunities:
        title = str(opp.get("title", "")).lower()
        tags = " ".join([str(t) for t in opp.get("tags", [])])
        text = title + " " + tags
        score = 55
        if any(kw in text for kw in ["software", "developer", "engineering", "ai", "ml", "intern", "hackathon"]):
            score += 15
        if any(kw in user_lower for kw in text.split()):
            score += 10
        analyzed_opps.append({
            "opportunity_id": str(opp.get("id")),
            "match_score": min(score, 82),
            "confidence": 60,
            "probability": "Medium",
            "difficulty": "Medium",
            "reason": f"{opp.get('organization', 'This organisation')} offers a strong engineering opportunity. Your technical background from VNR VJIET is relevant to this domain.",
            "advantages": ["VNR VJIET engineering background", "Technical problem-solving aptitude"],
            "missing_skills": ["Review full eligibility criteria"],
            "action_items": ["Apply via the direct link", "Tailor your resume to the role", "Prepare any required documents"]
        })

    return {
        "profile": {
            "summary": "Engineering student from VNR VJIET with technical skills seeking career opportunities.",
            "strengths": ["Engineering fundamentals", "Technical aptitude"],
            "weaknesses": ["AI profile analysis unavailable — use a concise profile for faster results"],
            "recommended_domains": ["Software Engineering", "AI/ML", "Web Development", "Open Source"],
            "profile_score": 65
        },
        "analyzed_opportunities": analyzed_opps
    }
