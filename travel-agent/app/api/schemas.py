from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class PlanRequest(BaseModel):
    user_query: str = Field(..., description="Natural language travel request")
    include_debug: bool = False


class PlanResponse(BaseModel):
    success: bool
    message: str
    data: Dict[str, Any]
    debug: Optional[Dict[str, Any]] = None
    warnings: List[str] = Field(default_factory=list)


class HealthResponse(BaseModel):
    status: str
    app_name: str
    env: str
    warnings: List[str] = Field(default_factory=list)
    services: Dict[str, Dict[str, object]]
    message: Optional[str] = None


class KnowledgeRefreshRequest(BaseModel):
    destination: str
    dimensions: List[str] = Field(default_factory=list)
    user_query: str = ""


class KnowledgeRefreshResponse(BaseModel):
    success: bool
    message: str
    destination: str
    documents: int
    warnings: List[str] = Field(default_factory=list)


class KnowledgeStatusResponse(BaseModel):
    success: bool
    destination: str
    local_documents: int
    cache_documents: int
    last_enriched_at: Optional[str] = None
