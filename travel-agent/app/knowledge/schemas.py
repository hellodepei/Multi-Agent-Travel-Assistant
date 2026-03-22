from __future__ import annotations

from datetime import datetime, timedelta
from typing import List, Literal, Optional

from pydantic import BaseModel, Field


class KnowledgeDocument(BaseModel):
    destination: str
    title: str
    category: str
    summary: str
    content: str
    tags: List[str] = Field(default_factory=list)
    source: str
    source_type: Literal["local", "cache", "external", "hybrid"] = "external"
    fetched_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    confidence: float = 0.5
    ttl_hours: int = 72
    is_long_term: bool = False

    @property
    def expires_at(self) -> str:
        fetched = datetime.fromisoformat(self.fetched_at)
        return (fetched + timedelta(hours=self.ttl_hours)).isoformat()


class KnowledgeGapResult(BaseModel):
    has_gap: bool
    reason: str
    missing_dimensions: List[str] = Field(default_factory=list)
    confidence: float = 1.0
    top_scores: List[float] = Field(default_factory=list)


class KnowledgeEnrichmentBatch(BaseModel):
    destination: str
    documents: List[KnowledgeDocument] = Field(default_factory=list)
    source: str = "external"
    warnings: List[str] = Field(default_factory=list)
    used_cache: bool = False


class KnowledgeStatus(BaseModel):
    destination: str
    local_documents: int = 0
    cache_documents: int = 0
    last_enriched_at: Optional[str] = None
