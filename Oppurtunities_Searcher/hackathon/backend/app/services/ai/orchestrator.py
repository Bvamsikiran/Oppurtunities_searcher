import asyncio
import logging
from datetime import datetime
import json
import time

from app.services.discovery.discovery_service import DiscoveryService
from app.services.ai.unified_agent import generate_unified_analysis
from app.services.ai.insights_agent import generate_insights
from app.services.ai.risk_reward_agent import generate_risk_reward_analysis
from app.services.ai.fallback_guidance_agent import generate_fallback_guidance

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("AI_Orchestrator")

def calculate_hybrid_score(ai_match: dict, opportunity: dict) -> float:
    base_score = ai_match.get("match_score", 0)
    priority = opportunity.get("priority", "Low")
    priority_bonus = {"High": 5, "Medium": 2, "Low": 0}.get(priority, 0)
    
    deadline_bonus = 0
    try:
        deadline_date = datetime.strptime(opportunity.get("deadline", ""), "%Y-%m-%d")
        days_left = (deadline_date - datetime.now()).days
        if 0 <= days_left <= 14:
            deadline_bonus = 5
        elif 14 < days_left <= 30:
            deadline_bonus = 3
    except ValueError:
        pass
        
    return min(100, base_score + priority_bonus + deadline_bonus)

async def run_discovery_pipeline(user_input: str):
    """
    Async generator that yields SSE JSON events detailing pipeline progress.
    """
    def make_event(event_type: str, message: str, data: dict = None):
        payload = {"type": event_type, "message": message}
        if data is not None:
            payload["data"] = data
        return f"data: {json.dumps(payload)}\n\n"

    try:
        logger.info("Pipeline started")
        yield make_event("progress", "Understanding profile")
        
        discovery_service = DiscoveryService()
        raw_opportunities = []
        
        async for item in discovery_service.discover_all():
            if isinstance(item, str):
                yield make_event("progress", item)
            else:
                raw_opportunities = item
                
        logger.info("Discovery Service completed")
        
        yield make_event("progress", "Selecting top candidates")
        
        # Lightweight heuristic filtering
        user_lower = user_input.lower()
        
        def heuristic_score(opp):
            score = 0
            safe_tags = [str(t) if not isinstance(t, dict) else str(t.get("name", t)) for t in opp.get("tags", [])]
            text = (opp.get("title", "") + " " + opp.get("description", "") + " " + " ".join(safe_tags)).lower()
            if any(kw in text for kw in ["software", "engineering", "intern", "hackathon", "developer"]):
                score += 1
            if any(kw in user_lower for kw in safe_tags):
                score += 2
            # Prefer non-offline sources
            if opp.get("provider") != "OfflineFixture":
                score += 1
            return score
            
        raw_opportunities.sort(key=heuristic_score, reverse=True)
        top_raw_opportunities = raw_opportunities[:12]
        
        yield make_event("progress", "AI evaluating opportunities")
        try:
            unified_output = await asyncio.wait_for(
                generate_unified_analysis(user_input, top_raw_opportunities),
                timeout=75.0
            )
        except asyncio.TimeoutError:
            logger.error("Unified analysis timed out after 75s — falling back to heuristic.")
            unified_output = None
        
        if not unified_output:
            # Build a minimal heuristic fallback so the pipeline can complete
            analyzed_opps = []
            for opp in top_raw_opportunities:
                analyzed_opps.append({
                    "opportunity_id": str(opp.get("id")),
                    "match_score": 60,
                    "confidence": 55,
                    "probability": "Medium",
                    "difficulty": "Medium",
                    "reason": "This opportunity aligns with your stated profile. Review requirements carefully.",
                    "advantages": ["Matches your primary interest area"],
                    "missing_skills": ["Verify full eligibility criteria"],
                    "action_items": ["Apply directly via the link", "Review requirements", "Prepare documents"]
                })
            unified_output = {
                "profile": {
                    "summary": "Motivated engineering student from VNR VJIET.",
                    "strengths": ["Eager learner", "Technical background"],
                    "weaknesses": ["Profile analysis timed out — try a more concise profile description"],
                    "recommended_domains": ["Software Engineering"],
                    "profile_score": 60
                },
                "analyzed_opportunities": analyzed_opps
            }
        logger.info("Unified Agent completed")
        
        profile = unified_output.get("profile", {})
        analyzed_opps = unified_output.get("analyzed_opportunities", [])
        
        combined_matches = []
        for raw_opp in top_raw_opportunities:
            analysis = next((item for item in analyzed_opps if item.get("opportunity_id") == raw_opp.get("id")), None)
            if analysis:
                combined = {**raw_opp, **analysis}
                combined["hybrid_score"] = calculate_hybrid_score(analysis, raw_opp)
                combined_matches.append(combined)
            
        combined_matches.sort(key=lambda x: x.get("hybrid_score", 0), reverse=True)
        top_matches = combined_matches[:8]
        
        yield make_event("progress", "Running advanced AI analysis (Insights, Risk, Fallback)...")
        
        # Run all secondary AI tasks in parallel to save time
        insights_task = asyncio.create_task(generate_insights(profile, top_matches))
        risk_reward_task = asyncio.create_task(generate_risk_reward_analysis(user_input, top_matches))
        fallback_task = asyncio.create_task(generate_fallback_guidance(user_input, top_matches))
        
        results = await asyncio.gather(
            insights_task, risk_reward_task, fallback_task,
            return_exceptions=True
        )
        
        insights = results[0] if not isinstance(results[0], Exception) else []
        risk_reward_results = results[1] if not isinstance(results[1], Exception) else {}
        fallback_results = results[2] if not isinstance(results[2], Exception) else {}
        
        if isinstance(results[0], Exception): logger.error(f"Insights error: {results[0]}")
        if isinstance(results[1], Exception): logger.error(f"Risk error: {results[1]}")
        if isinstance(results[2], Exception): logger.error(f"Fallback error: {results[2]}")
        
        # Merge results back into top_matches
        for opp in top_matches:
            opp_id = opp.get("id")
            if opp_id in risk_reward_results:
                opp.update(risk_reward_results[opp_id])
            if opp_id in fallback_results:
                opp["fallback_guidance"] = fallback_results[opp_id]
        
        final_data = {
            "profile": profile,
            "matches": top_matches,
            "insights": insights
        }
        
        logger.info("Sending complete event")
        yield make_event("complete", "Completed", final_data)
        
    except Exception as e:
        logger.error(f"Pipeline failed: {str(e)}")
        yield make_event("error", f"Pipeline failed: {str(e)}")
    finally:
        logger.info("Closing stream")
