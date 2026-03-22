from __future__ import annotations

from typing import List, Optional

from app.config import get_settings
from app.knowledge.repository import KnowledgeRepository
from app.knowledge.schemas import KnowledgeDocument
from app.rag.ingest import ingest_knowledge_base


class KnowledgeUpsertService:
    def __init__(self, repository: Optional[KnowledgeRepository] = None) -> None:
        self.repository = repository or KnowledgeRepository()
        self.settings = get_settings()

    def upsert_documents(self, documents: List[KnowledgeDocument]) -> int:
        qualified = [doc for doc in documents if self._should_upsert(doc)]
        if not qualified:
            return 0
        for doc in qualified:
            self.repository.upsert_long_term_document(doc)
        ingest_knowledge_base()
        return len(qualified)

    def _should_upsert(self, document: KnowledgeDocument) -> bool:
        if not document.is_long_term:
            return False
        if document.source_type == "cache":
            return False
        if document.confidence < self.settings.long_term_confidence_threshold:
            return False
        if len(document.content) < self.settings.long_term_min_content_length:
            return False
        realtime_markers = ["今日", "实时", "分钟", "当前", "天气", "价格", "关闭"]
        if any(marker in document.content for marker in realtime_markers):
            return False
        return True
