from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from app.api.schemas import (
    HealthResponse,
    KnowledgeRefreshRequest,
    KnowledgeRefreshResponse,
    KnowledgeStatusResponse,
    PlanRequest,
    PlanResponse,
)
from app.config import get_settings
from app.knowledge.external_enrichment_service import ExternalEnrichmentService
from app.knowledge.knowledge_cache import KnowledgeCache
from app.knowledge.knowledge_upsert_service import KnowledgeUpsertService
from app.knowledge.repository import KnowledgeRepository
from app.orchestrator import TravelOrchestrator
from app.presenters.plan_presenter import PlanPresenter

router = APIRouter()
orchestrator = TravelOrchestrator()
presenter = PlanPresenter()
cache = KnowledgeCache()
repository = KnowledgeRepository()
enrichment = ExternalEnrichmentService()
upsert_service = KnowledgeUpsertService(repository=repository)


@router.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    settings = get_settings()
    warnings = settings.config_warnings()
    return HealthResponse(
        status="ok",
        app_name=settings.app_name,
        env=settings.app_env,
        warnings=warnings,
        services=settings.service_status(),
        message="Some services will gracefully fallback if API keys are missing." if warnings else "All configured providers look ready.",
    )


@router.post("/plan", response_model=PlanResponse)
def generate_plan(payload: PlanRequest) -> PlanResponse:
    query = payload.user_query.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Travel request cannot be empty.")

    try:
        state = orchestrator.run(query)
        data = presenter.present(state)
        return PlanResponse(
            success=True,
            message="Travel plan generated successfully.",
            data=data,
            debug=data["raw_json"] if payload.include_debug else None,
            warnings=data.get("system_warnings", []),
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Failed to generate plan: {}".format(exc))


@router.post("/knowledge/refresh", response_model=KnowledgeRefreshResponse)
def refresh_knowledge(payload: KnowledgeRefreshRequest) -> KnowledgeRefreshResponse:
    destination = payload.destination.strip()
    if not destination:
        raise HTTPException(status_code=400, detail="Destination cannot be empty.")

    batch = enrichment.enrich(
        destination=destination,
        dimensions=payload.dimensions or ["景点", "美食", "交通"],
        user_query=payload.user_query or destination,
    )
    cache.upsert_many(batch.documents)
    upserted = upsert_service.upsert_documents(batch.documents)
    return KnowledgeRefreshResponse(
        success=True,
        message="Knowledge enrichment finished.",
        destination=destination,
        documents=len(batch.documents),
        warnings=batch.warnings + (["{} documents promoted to long-term knowledge.".format(upserted)] if upserted else []),
    )


@router.get("/knowledge/status", response_model=KnowledgeStatusResponse)
def knowledge_status(destination: str = Query(..., description="Destination name")) -> KnowledgeStatusResponse:
    cache_status = cache.status(destination)
    local_documents = len(repository.list_long_term_docs(destination))
    return KnowledgeStatusResponse(
        success=True,
        destination=destination,
        local_documents=local_documents,
        cache_documents=cache_status["cache_documents"],
        last_enriched_at=cache_status["last_enriched_at"],
    )
