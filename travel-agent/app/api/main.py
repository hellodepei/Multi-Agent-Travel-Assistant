from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.config import get_settings

settings = get_settings()

app = FastAPI(title=settings.app_name, version="0.3.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(router, prefix="/api", tags=["travel"])


@app.get("/")
def root() -> dict:
    return {
        "message": "{} API is running".format(settings.app_name),
        "health": "/api/health",
        "plan": "/api/plan",
        "knowledge_refresh": "/api/knowledge/refresh",
        "knowledge_status": "/api/knowledge/status",
    }
