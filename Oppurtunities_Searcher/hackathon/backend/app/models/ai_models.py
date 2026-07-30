from pydantic import BaseModel
from typing import List

class ProfileOutput(BaseModel):
    summary: str
    strengths: List[str]
    weaknesses: List[str]
    recommended_domains: List[str]
    profile_score: int

class MatchingOutput(BaseModel):
    match_score: int
    confidence: int
    reason: str
    missing_skills: List[str]
    advantages: List[str]
    recommended_next_step: str
    probability: str
    difficulty: str
    time_estimate: str
    action_items: List[str]

class InsightsOutput(BaseModel):
    insights: List[str]

class AnalysisResponse(BaseModel):
    profile: ProfileOutput
    matches: List[dict] # We'll return the opportunity dict merged with MatchingOutput
    insights: List[str]

class TimelineTask(BaseModel):
    task: str
    priority: str
    estimated_time: str

class RoadmapOutput(BaseModel):
    timeline: List[TimelineTask]

class AnalyzedOpportunity(BaseModel):
    opportunity_id: str
    match_score: int
    confidence: int
    probability: str
    difficulty: str
    reason: str
    advantages: List[str]
    missing_skills: List[str]
    action_items: List[str]

class UnifiedAnalysisOutput(BaseModel):
    profile: ProfileOutput
    analyzed_opportunities: List[AnalyzedOpportunity]
