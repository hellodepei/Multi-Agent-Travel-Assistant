from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List

from app.config import ENRICHED_KB_DIR, KNOWLEDGE_CACHE_FILE, KNOWLEDGE_DATA_DIR, KNOWLEDGE_BASE_DIR
from app.knowledge.schemas import KnowledgeDocument


class KnowledgeRepository:
    def __init__(self) -> None:
        KNOWLEDGE_DATA_DIR.mkdir(parents=True, exist_ok=True)
        ENRICHED_KB_DIR.mkdir(parents=True, exist_ok=True)

    def load_cache_records(self) -> List[Dict]:
        if not KNOWLEDGE_CACHE_FILE.exists():
            return []
        return json.loads(KNOWLEDGE_CACHE_FILE.read_text(encoding="utf-8"))

    def save_cache_records(self, records: List[Dict]) -> None:
        KNOWLEDGE_CACHE_FILE.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")

    def list_long_term_docs(self, destination: str = "") -> List[Path]:
        docs = list(KNOWLEDGE_BASE_DIR.rglob("*.json")) + list(KNOWLEDGE_BASE_DIR.rglob("*.md"))
        if not destination:
            return docs
        return [path for path in docs if destination.lower() in path.name.lower()]

    def upsert_long_term_document(self, document: KnowledgeDocument) -> Path:
        safe_name = "{}_{}.json".format(
            document.destination.replace("/", "_").replace(" ", "_"),
            document.title.replace("/", "_").replace(" ", "_"),
        )
        target = ENRICHED_KB_DIR / safe_name
        existing = {}
        if target.exists():
            existing = json.loads(target.read_text(encoding="utf-8"))
        payload = {**existing, **document.model_dump(), "updated_at": datetime.utcnow().isoformat()}
        target.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        return target
