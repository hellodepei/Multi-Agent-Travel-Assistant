from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field


class TravelProfile(BaseModel):
    origin: Optional[str] = None
    destination: Optional[str] = None
    departure_date: Optional[str] = None
    return_date: Optional[str] = None
    duration_days: int = 3
    budget: Optional[float] = None
    budget_currency: str = "CNY"
    travel_style: str = "balanced"
    preferences: List[str] = Field(default_factory=list)
    constraints: List[str] = Field(default_factory=list)
    companions: List[str] = Field(default_factory=list)
    pace: Literal["slow", "balanced", "fast"] = "balanced"
    notes: List[str] = Field(default_factory=list)


class KnowledgeItem(BaseModel):
    source: str
    title: str
    content: str
    score: float
    tags: List[str] = Field(default_factory=list)
    source_type: str = "local"


class KnowledgeSummary(BaseModel):
    destination: Optional[str] = None
    highlights: List[str] = Field(default_factory=list)
    seasonal_tips: List[str] = Field(default_factory=list)
    themed_suggestions: List[str] = Field(default_factory=list)
    rainy_day_options: List[str] = Field(default_factory=list)
    cautions: List[str] = Field(default_factory=list)
    raw_items: List[KnowledgeItem] = Field(default_factory=list)
    source_breakdown: Dict[str, int] = Field(default_factory=dict)


class KnowledgeGapInfo(BaseModel):
    has_gap: bool = False
    reason: str = ""
    missing_dimensions: List[str] = Field(default_factory=list)
    confidence: float = 1.0
    top_scores: List[float] = Field(default_factory=list)


class KnowledgeEnrichmentInfo(BaseModel):
    cache_hit: bool = False
    used_external_enrichment: bool = False
    temporary_documents: int = 0
    long_term_upserts: int = 0
    warnings: List[str] = Field(default_factory=list)


class TimeSlotPlan(BaseModel):
    slot: Literal["morning", "afternoon", "evening"]
    title: str
    location: str
    category: str
    details: str
    indoor: bool = False
    estimated_cost: float = 0.0


class DayPlan(BaseModel):
    day: int
    theme: str
    area: str
    focus: str
    pace: str
    slots: List[TimeSlotPlan] = Field(default_factory=list)
    notes: List[str] = Field(default_factory=list)
    weather_hint: Optional[str] = None


class ItineraryPlan(BaseModel):
    overall_strategy: List[str] = Field(default_factory=list)
    daily_plan: List[DayPlan] = Field(default_factory=list)
    hotel_area_recommendation: Optional[str] = None
    fallback_notes: List[str] = Field(default_factory=list)


class ToolObservation(BaseModel):
    tool_name: str
    input_data: Dict[str, Any]
    output_data: Dict[str, Any]


class LogisticsInfo(BaseModel):
    weather: List[ToolObservation] = Field(default_factory=list)
    routes: List[ToolObservation] = Field(default_factory=list)
    currency: List[ToolObservation] = Field(default_factory=list)
    pois: List[ToolObservation] = Field(default_factory=list)
    hotel_area: List[ToolObservation] = Field(default_factory=list)
    area_advice: List[str] = Field(default_factory=list)


class BudgetBreakdown(BaseModel):
    transportation: float = 0.0
    hotel: float = 0.0
    food: float = 0.0
    tickets: float = 0.0
    local_transport: float = 0.0
    miscellaneous: float = 0.0
    total: float = 0.0
    within_budget: bool = True
    optimization_suggestions: List[str] = Field(default_factory=list)


class ReflectionResult(BaseModel):
    issues: List[str] = Field(default_factory=list)
    strengths: List[str] = Field(default_factory=list)
    revised_suggestions: List[str] = Field(default_factory=list)
    revised_plan: Optional[ItineraryPlan] = None
    approved: bool = True


class FinalTravelPlan(BaseModel):
    summary: str
    selected_skill: str
    profile: TravelProfile
    knowledge_summary: KnowledgeSummary
    itinerary: ItineraryPlan
    logistics: LogisticsInfo
    budget: BudgetBreakdown
    reflection: ReflectionResult
    next_actions: List[str] = Field(default_factory=list)


class TravelAgentState(BaseModel):
    user_request: str
    selected_skill: str = "trip_planning_skill"
    profile: TravelProfile = Field(default_factory=TravelProfile)
    knowledge_summary: KnowledgeSummary = Field(default_factory=KnowledgeSummary)
    knowledge_gap: KnowledgeGapInfo = Field(default_factory=KnowledgeGapInfo)
    knowledge_enrichment: KnowledgeEnrichmentInfo = Field(default_factory=KnowledgeEnrichmentInfo)
    itinerary: ItineraryPlan = Field(default_factory=ItineraryPlan)
    logistics: LogisticsInfo = Field(default_factory=LogisticsInfo)
    budget: BudgetBreakdown = Field(default_factory=BudgetBreakdown)
    reflection: ReflectionResult = Field(default_factory=ReflectionResult)
    final_plan: Optional[FinalTravelPlan] = None
    skill_context: Dict[str, Any] = Field(default_factory=dict)
    execution_plan: List[str] = Field(default_factory=list)
    logs: List[str] = Field(default_factory=list)
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())

    def add_log(self, message: str) -> None:
        self.logs.append(message)
