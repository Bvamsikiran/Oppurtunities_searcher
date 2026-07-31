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
        top_raw_opportunities = raw_opportunities[:25]
        
        yield make_event("progress", "AI evaluating opportunities")
        unified_output = await generate_unified_analysis(user_input, top_raw_opportunities)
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
        
        yield make_event("progress", "Generating personalized insights")
        insights = await generate_insights(profile, top_matches)
        logger.info("Insights Agent completed")
        
        yield make_event("progress", "Scoring risk & reward...")
        risk_reward_results = await generate_risk_reward_analysis(user_input, top_matches)
        
        yield make_event("progress", "Generating fallback plans...")
        fallback_results = await generate_fallback_guidance(user_input, top_matches)
        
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
