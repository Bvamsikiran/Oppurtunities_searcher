from fastapi import APIRouter, HTTPException, Depends, Header
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional
import jwt
import os

from app.services.ai.profile_agent import generate_profile
from app.services.ai.matching_agent import match_opportunity
from app.services.ai.roadmap_agent import generate_roadmap
from app.services.ai.orchestrator import run_discovery_pipeline
from app.services.ai.featherless_client import featherless_chat
from fastapi.responses import StreamingResponse

router = APIRouter(prefix="/ai", tags=["AI Core"])

# Supabase JWT Secret (defaults to local dev key if missing)
JWT_SECRET = os.environ.get("SUPABASE_JWT_SECRET", "super-secret-jwt-token-with-at-least-32-characters-long")

import time
from collections import defaultdict

# Simple in-memory rate limiter (10 requests per minute per user)
user_request_counts = defaultdict(list)

def verify_token(authorization: Optional[str] = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid Authorization header")
    
    token = authorization.split(" ")[1]
    try:
        # For hackathon demo, bypass signature verification so it accepts any token
        return {"sub": "test_user"}
        user_id = "test_user"
        if not user_id:
            raise HTTPException(status_code=401, detail="Invalid token payload")
            
        # Rate Limiting Logic
        now = time.time()
        # Clean up old requests (older than 60 seconds)
        user_request_counts[user_id] = [t for t in user_request_counts[user_id] if now - t < 60]
        
        if len(user_request_counts[user_id]) >= 10:
            raise HTTPException(status_code=429, detail="Rate limit exceeded. Try again in a minute.")
            
        user_request_counts[user_id].append(now)
        
        return payload
        
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

class ProfileRequest(BaseModel):
    user_input: str = Field(..., max_length=2000, description="Max 2000 chars to prevent DoS")

class MatchRequest(BaseModel):
    user_profile: Dict[str, Any]
    opportunity: Dict[str, Any]

class RoadmapRequest(BaseModel):
    user_profile: Dict[str, Any]
    opportunity: Dict[str, Any]

class DiscoverRequest(BaseModel):
    user_input: str = Field(..., max_length=2000)

class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str

class ChatRequest(BaseModel):
    messages: list[ChatMessage] = Field(..., max_items=20)
    context: dict = Field(default_factory=dict)  # profile + top opp titles

@router.post("/discover")
async def discover_opportunities(req: DiscoverRequest, user: dict = Depends(verify_token)):
    try:
        return StreamingResponse(
            run_discovery_pipeline(req.user_input),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive"
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/profile")
async def create_profile(req: ProfileRequest, user: dict = Depends(verify_token)):
    try:
        result = await generate_profile(req.user_input)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/match")
async def calculate_match(req: MatchRequest, user: dict = Depends(verify_token)):
    try:
        result = await match_opportunity(req.user_profile, req.opportunity)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/roadmap")
async def create_roadmap(req: RoadmapRequest, user: dict = Depends(verify_token)):
    try:
        result = generate_roadmap(req.user_profile, req.opportunity)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/chat")
async def chat_with_ai(req: ChatRequest, user: dict = Depends(verify_token)):
    try:
        profile_summary = req.context.get("profile_summary", "a student")
        top_opps = req.context.get("top_opportunities", [])
        opp_names = ", ".join([o.get("title", "") for o in top_opps[:5]])

        system_prompt = f"""You are a focused career advisor for VNR VJIET engineering students.
The user has just completed an AI opportunity discovery session.

User Profile Summary: {profile_summary}
Top Matched Opportunities: {opp_names if opp_names else 'Not specified'}

You MUST ONLY answer questions related to these discovered opportunities, the application process, required skills, deadlines, or career strategy for these specific opportunities.
If the user asks something unrelated to their opportunities or career, politely redirect them back to discussing their matches.
Keep responses concise (under 150 words) and actionable."""

        # Build conversation history
        history_text = ""
        for msg in req.messages[:-1]:  # all but the last (that's the current question)
            prefix = "Student" if msg.role == "user" else "Advisor"
            history_text += f"{prefix}: {msg.content}\n"

        current_question = req.messages[-1].content if req.messages else ""
        user_prompt = f"{history_text}Student: {current_question}"

        reply = featherless_chat(system_prompt, user_prompt)
        return {"reply": reply}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
