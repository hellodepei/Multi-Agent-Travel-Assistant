from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Optional

import httpx

from app.config import get_settings


@dataclass
class ProviderResult:
    success: bool
    data: Dict[str, Any]
    source: str
    warning: Optional[str] = None
    fallback_used: bool = False
    raw: Dict[str, Any] = field(default_factory=dict)


class ProviderError(RuntimeError):
    pass


def build_client() -> httpx.Client:
    settings = get_settings()
    return httpx.Client(timeout=settings.default_timeout_seconds, headers={"User-Agent": "travel-agent/1.0"})
