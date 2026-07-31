from pydantic import BaseModel
from typing import List, Optional

# ── Existing Models ──────────────────────────────────────────────────────────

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
    matches: List[dict]
    insights: List[str]

class TimelineTask(BaseModel):
    task: str
    priority: str
    estimated_time: str
    details: Optional[str] = None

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


# ── New: Risk-Reward Models ───────────────────────────────────────────────────

class Endorsement(BaseModel):
    author: str               # e.g. "3rd Year Senior - CSE", "Prof. Sharma - HOD"
    comment: str
    verified_badge: bool

class RiskRewardResult(BaseModel):
    opportunity_id: str
    risk_reward_score: int    # 0-100: higher = lower risk + higher reward
    effort_level: str         # "low" | "medium" | "high"
    reward_types: List[str]   # subset of ["money","experience","certificate","attendance_waiver"]
    stipend_amount: str       # e.g. "₹7000/month" or "None"
    why_low_risk: str         # 1-sentence safety explanation
    why_high_reward: str      # 1-sentence benefit explanation
    endorsements: List[Endorsement]

class BatchRiskRewardOutput(BaseModel):
    results: List[RiskRewardResult]


# ── New: Fallback Guidance Models ────────────────────────────────────────────

class FallbackGuidanceResult(BaseModel):
    opportunity_id: str
    key_takeaway: str           # skill/insight from just applying
    worst_case_learning: str    # what student gains even if rejected
    ten_minute_plan: List[str]  # exactly 3 quick action steps

class BatchFallbackOutput(BaseModel):
    results: List[FallbackGuidanceResult]
