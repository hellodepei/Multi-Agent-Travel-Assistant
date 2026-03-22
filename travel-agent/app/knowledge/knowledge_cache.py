from __future__ import annotations

from datetime import datetime, timedelta
from typing import List, Optional

from app.config import get_settings
from app.knowledge.repository import KnowledgeRepository
from app.knowledge.schemas import KnowledgeDocument


class KnowledgeCache:
    def __init__(self, repository: Optional[KnowledgeRepository] = None) -> None:
        self.repository = repository or KnowledgeRepository()
        self.settings = get_settings()

    def _load(self) -> List[KnowledgeDocument]:
        records = self.repository.load_cache_records()
        documents = [KnowledgeDocument.model_validate(record) for record in records]
        return [doc for doc in documents if not self._is_expired(doc)]

    def _save(self, documents: List[KnowledgeDocument]) -> None:
        self.repository.save_cache_records([doc.model_dump() for doc in documents])

    @staticmethod
    def _is_expired(document: KnowledgeDocument) -> bool:
        fetched = datetime.fromisoformat(document.fetched_at)
        return datetime.utcnow() > fetched + timedelta(hours=document.ttl_hours)

    def get_by_destination(self, destination: str, category: str = "") -> List[KnowledgeDocument]:
        docs = [doc for doc in self._load() if doc.destination == destination]
        if category:
            docs = [doc for doc in docs if doc.category == category or category in doc.tags]
        return docs

    def search(self, destination: str, dimensions: List[str]) -> List[KnowledgeDocument]:
        docs = self.get_by_destination(destination)
        if not dimensions:
            return docs
        return [doc for doc in docs if any(dimension in doc.category or dimension in doc.tags or dimension in doc.content for dimension in dimensions)]

    def upsert_many(self, documents: List[KnowledgeDocument]) -> None:
        existing = self._load()
        key_to_doc = {
            (doc.destination, doc.title, doc.category, doc.source): doc for doc in existing
        }
        for doc in documents:
            key_to_doc[(doc.destination, doc.title, doc.category, doc.source)] = doc
        self._save(list(key_to_doc.values()))

    def status(self, destination: str) -> dict:
        docs = self.get_by_destination(destination)
        latest = max((doc.updated_at for doc in docs), default=None)
        return {"destination": destination, "cache_documents": len(docs), "last_enriched_at": latest}
