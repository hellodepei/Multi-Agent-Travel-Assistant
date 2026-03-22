from __future__ import annotations

from typing import Any, Dict, List

from app.config import get_settings
from app.knowledge.schemas import KnowledgeDocument, KnowledgeEnrichmentBatch


class KnowledgeNormalizer:
    def __init__(self) -> None:
        self.settings = get_settings()

    def from_poi_batch(self, destination: str, category: str, pois: List[Dict[str, Any]], source: str) -> List[KnowledgeDocument]:
        docs: List[KnowledgeDocument] = []
        if not pois:
            return docs
        poi_names = [poi.get("name") for poi in pois if poi.get("name")]
        summary = "{} 推荐点位：{}".format(category, "、".join(poi_names[:5]))
        docs.append(
            KnowledgeDocument(
                destination=destination,
                title="{} {} 推荐".format(destination, category),
                category=category,
                summary=summary,
                content="；".join(
                    "{}：{}".format(poi.get("name"), poi.get("address", "地址待补充")) for poi in pois[:5]
                ),
                tags=[destination, category],
                source=source,
                source_type="external",
                confidence=0.76,
                ttl_hours=self.settings.cache_ttl_hours,
                is_long_term=True if category in {"动漫", "美食", "亲子", "博物馆", "历史", "雨天", "室内"} else False,
            )
        )
        return docs

    def from_search_snippets(self, destination: str, dimension: str, items: List[Dict[str, Any]], source: str) -> List[KnowledgeDocument]:
        docs: List[KnowledgeDocument] = []
        for item in items[:3]:
            snippet = item.get("snippet") or item.get("title") or ""
            title = item.get("title") or "{} {}".format(destination, dimension)
            docs.append(
                KnowledgeDocument(
                    destination=destination,
                    title=title[:80],
                    category=dimension,
                    summary=snippet[:180],
                    content="{} {}".format(title, snippet).strip(),
                    tags=[destination, dimension],
                    source=source,
                    source_type="external",
                    confidence=0.7,
                    ttl_hours=self.settings.cache_ttl_hours,
                    is_long_term=dimension in {"动漫", "美食", "亲子", "雨天", "室内", "历史"},
                )
            )
        return docs

    def build_batch(self, destination: str, documents: List[KnowledgeDocument], source: str, warnings: List[str]) -> KnowledgeEnrichmentBatch:
        return KnowledgeEnrichmentBatch(destination=destination, documents=documents, source=source, warnings=warnings)
