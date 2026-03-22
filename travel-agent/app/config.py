from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Dict, List, Optional

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent
APP_DIR = BASE_DIR / "app"
RAG_DIR = APP_DIR / "rag"
KNOWLEDGE_BASE_DIR = RAG_DIR / "knowledge_base"
VECTOR_STORE_DIR = RAG_DIR / ".vector_store"
KNOWLEDGE_DIR = APP_DIR / "knowledge"
KNOWLEDGE_DATA_DIR = KNOWLEDGE_DIR / "data"
KNOWLEDGE_CACHE_FILE = KNOWLEDGE_DATA_DIR / "enrichment_cache.json"
ENRICHED_KB_DIR = KNOWLEDGE_BASE_DIR / "enriched"

DEFAULT_EMBEDDING_DIM = 64
DEFAULT_TOP_K = 4
DEFAULT_CURRENCY = "CNY"
DEFAULT_EXCHANGE_RATES = {
    ("JPY", "CNY"): 0.048,
    ("CNY", "JPY"): 20.8,
    ("USD", "CNY"): 7.2,
    ("CNY", "USD"): 0.139,
    ("USD", "JPY"): 149.0,
    ("JPY", "USD"): 0.0067,
}


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
        populate_by_name=True,
    )

    app_name: str = "Multi-Agent Travel Assistant"
    app_env: str = "development"
    app_debug: bool = Field(default=False, alias="APP_DEBUG")
    strict_config: bool = False
    default_timeout_seconds: float = 12.0

    use_langgraph: bool = True
    llm_provider: str = "mock"
    llm_model: str = Field(default="mock-travel-planner", validation_alias=AliasChoices("LLM_MODEL", "LLM_MODEL_ID"))
    llm_api_key: Optional[str] = Field(default=None, validation_alias=AliasChoices("LLM_API_KEY", "API_KEY"))
    llm_base_url: Optional[str] = Field(default=None, validation_alias=AliasChoices("LLM_BASE_URL", "BASE_URL"))

    weather_provider: str = "amap"
    weather_api_key: Optional[str] = Field(
        default=None,
        validation_alias=AliasChoices("WEATHER_API_KEY", "AMAP_WEATHER_API_KEY", "MAP_API_KEY", "AMAP_API_KEY"),
    )
    weather_base_url: str = "https://restapi.amap.com"

    map_provider: str = "amap"
    map_api_key: Optional[str] = Field(default=None, validation_alias=AliasChoices("MAP_API_KEY", "AMAP_API_KEY"))
    map_base_url: str = "https://restapi.amap.com"

    poi_provider: str = "amap"
    poi_api_key: Optional[str] = Field(
        default=None,
        validation_alias=AliasChoices("POI_API_KEY", "AMAP_POI_API_KEY", "MAP_API_KEY", "AMAP_API_KEY"),
    )
    poi_base_url: str = "https://restapi.amap.com"

    currency_provider: str = "exchangerate_api"
    currency_api_key: Optional[str] = None
    currency_base_url: str = "https://v6.exchangerate-api.com/v6"

    hotel_provider: str = "amap_area_rules"
    hotel_api_key: Optional[str] = Field(default=None, validation_alias=AliasChoices("HOTEL_API_KEY", "POI_API_KEY", "MAP_API_KEY", "AMAP_API_KEY"))
    hotel_base_url: Optional[str] = None

    search_provider: str = "serpapi"
    search_api_key: Optional[str] = Field(default=None, validation_alias=AliasChoices("SEARCH_API_KEY", "SERPAPI_API_KEY"))
    search_base_url: str = "https://serpapi.com/search.json"

    frontend_api_url: str = "http://127.0.0.1:8000"
    frontend_allow_local_fallback: bool = True
    frontend_origin: str = "http://localhost:5173"

    cache_ttl_hours: int = 72
    knowledge_gap_score_threshold: float = 0.14
    knowledge_gap_min_results: int = 2
    knowledge_gap_confidence_threshold: float = 0.6
    long_term_confidence_threshold: float = 0.78
    long_term_min_content_length: int = 120

    cors_origins: List[str] = Field(
        default_factory=lambda: [
            "http://127.0.0.1:8000",
            "http://localhost:8000",
            "http://127.0.0.1:8501",
            "http://localhost:8501",
            "http://127.0.0.1:5173",
            "http://localhost:5173",
        ]
    )

    def service_status(self) -> Dict[str, Dict[str, object]]:
        return {
            "llm": {"provider": self.llm_provider, "configured": bool(self.llm_api_key or self.llm_provider == "mock")},
            "weather": {"provider": self.weather_provider, "configured": bool(self.weather_api_key)},
            "map": {"provider": self.map_provider, "configured": bool(self.map_api_key)},
            "poi": {"provider": self.poi_provider, "configured": bool(self.poi_api_key)},
            "currency": {"provider": self.currency_provider, "configured": bool(self.currency_api_key)},
            "hotel": {"provider": self.hotel_provider, "configured": bool(self.hotel_api_key or self.poi_api_key or self.map_api_key)},
            "search": {"provider": self.search_provider, "configured": bool(self.search_api_key)},
        }

    def config_warnings(self) -> List[str]:
        warnings: List[str] = []
        for name, status in self.service_status().items():
            if not status["configured"]:
                warnings.append(
                    "{} provider '{}' is not fully configured; fallback mode will be used.".format(
                        name, status["provider"]
                    )
                )
        return warnings

    def validate_or_raise(self) -> None:
        if not self.strict_config:
            return
        missing = self.config_warnings()
        if missing:
            raise RuntimeError("Invalid .env configuration:\n- " + "\n- ".join(missing))

    @property
    def debug(self) -> bool:
        return self.app_debug


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    settings = Settings()
    settings.validate_or_raise()
    return settings


settings = get_settings()
USE_LANGGRAPH = settings.use_langgraph
LLM_PROVIDER = settings.llm_provider
LLM_MODEL = settings.llm_model
