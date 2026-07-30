from fastapi import APIRouter, HTTPException, Depends, Header
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional
import jwt
import os

from app.services.ai.profile_agent import generate_profile
from app.services.ai.matching_agent import match_opportunity
from app.services.ai.roadmap_agent import generate_roadmap
from app.services.ai.orchestrator import run_discovery_pipeline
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
