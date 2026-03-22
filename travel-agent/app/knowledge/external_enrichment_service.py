from __future__ import annotations

from typing import Any, Dict, List

import httpx

from app.config import get_settings
from app.knowledge.knowledge_normalizer import KnowledgeNormalizer
from app.knowledge.schemas import KnowledgeEnrichmentBatch
from app.tools.poi_tool import poi_search_tool


class ExternalEnrichmentService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.normalizer = KnowledgeNormalizer()

    def enrich(self, destination: str, dimensions: List[str], user_query: str) -> KnowledgeEnrichmentBatch:
        warnings: List[str] = []
        documents = []

        for dimension in dimensions[:4]:
            poi_category = self._to_poi_category(dimension)
            poi_result = poi_search_tool(destination, poi_category)
            if poi_result.warning:
                warnings.append(poi_result.warning)
            documents.extend(
                self.normalizer.from_poi_batch(
                    destination=destination,
                    category=dimension or poi_category,
                    pois=poi_result.pois,
                    source="poi:{}".format(poi_result.source),
                )
            )

        search_docs = self._search_web(destination, dimensions, user_query)
        documents.extend(search_docs["documents"])
        warnings.extend(search_docs["warnings"])

        deduped = []
        seen = set()
        for doc in documents:
            key = (doc.destination, doc.title, doc.category, doc.summary)
            if key in seen:
                continue
            seen.add(key)
            deduped.append(doc)

        return self.normalizer.build_batch(destination=destination, documents=deduped, source="external_enrichment", warnings=warnings)

    @staticmethod
    def _to_poi_category(dimension: str) -> str:
        mapping = {
            "慢节奏": "景点",
            "预算": "景点",
            "雨天": "室内",
            "亲子": "亲子",
            "动漫": "动漫",
            "美食": "美食",
            "历史": "历史",
            "室内": "室内",
        }
        return mapping.get(dimension, "景点")

    def _search_web(self, destination: str, dimensions: List[str], user_query: str) -> Dict[str, Any]:
        if not self.settings.search_api_key:
            return {
                "documents": [],
                "warnings": ["Missing SEARCH_API_KEY / SERPAPI_API_KEY, search enrichment skipped."],
            }

        documents = []
        warnings: List[str] = []
        with httpx.Client(timeout=self.settings.default_timeout_seconds) as client:
            for dimension in dimensions[:3]:
                try:
                    resp = client.get(
                        self.settings.search_base_url,
                        params={
                            "engine": "google",
                            "q": "{} {} 旅游 {}".format(destination, dimension, user_query[:30]),
                            "api_key": self.settings.search_api_key,
                            "hl": "zh-cn",
                            "gl": "cn",
                        },
                    )
                    resp.raise_for_status()
                    payload = resp.json()
                    organic = payload.get("organic_results", [])
                    documents.extend(
                        self.normalizer.from_search_snippets(
                            destination=destination,
                            dimension=dimension,
                            items=organic,
                            source="serpapi",
                        )
                    )
                except Exception as exc:  # pragma: no cover
                    warnings.append("Search enrichment failed for {}: {}".format(dimension, exc))
        return {"documents": documents, "warnings": warnings}
