from __future__ import annotations

from typing import Dict, List, Optional

from app.knowledge.external_enrichment_service import ExternalEnrichmentService
from app.knowledge.knowledge_cache import KnowledgeCache
from app.knowledge.knowledge_gap_detector import KnowledgeGapDetector
from app.knowledge.knowledge_upsert_service import KnowledgeUpsertService
from app.rag.retriever import LocalVectorRetriever
from app.state import KnowledgeEnrichmentInfo, KnowledgeGapInfo, KnowledgeItem, KnowledgeSummary, TravelAgentState


class DestinationKnowledgeAgent:
    name = "destination_knowledge_agent"

    def __init__(
        self,
        retriever: Optional[LocalVectorRetriever] = None,
        cache: Optional[KnowledgeCache] = None,
        gap_detector: Optional[KnowledgeGapDetector] = None,
        external_enrichment: Optional[ExternalEnrichmentService] = None,
        upsert_service: Optional[KnowledgeUpsertService] = None,
    ) -> None:
        self.retriever = retriever or LocalVectorRetriever()
        self.cache = cache or KnowledgeCache()
        self.gap_detector = gap_detector or KnowledgeGapDetector()
        self.external_enrichment = external_enrichment or ExternalEnrichmentService()
        self.upsert_service = upsert_service or KnowledgeUpsertService()

    def run(self, state: TravelAgentState) -> TravelAgentState:
        destination = state.profile.destination or "东京"
        dimensions = list(dict.fromkeys(state.profile.preferences + state.profile.constraints))
        query = " ".join([destination, *dimensions, "景点 美食 交通 雨天 注意事项 玩法"])

        local_summary = self.retriever.summarize(query=query, destination=destination)
        local_raw_items = [KnowledgeItem(**item, source_type="local") for item in local_summary["raw_items"]]
        state.knowledge_summary = KnowledgeSummary(
            destination=destination,
            highlights=local_summary["highlights"],
            seasonal_tips=local_summary["seasonal_tips"],
            themed_suggestions=local_summary["themed_suggestions"],
            rainy_day_options=local_summary["rainy_day_options"],
            cautions=local_summary["cautions"],
            raw_items=local_raw_items,
            source_breakdown=local_summary.get("source_breakdown", {"local": len(local_raw_items)}),
        )

        gap = self.gap_detector.evaluate(state.knowledge_summary, state.profile)
        state.knowledge_gap = KnowledgeGapInfo(**gap.model_dump())
        enrichment = KnowledgeEnrichmentInfo()

        if gap.has_gap:
            cache_docs = self.cache.search(destination, gap.missing_dimensions)
            enrichment.cache_hit = bool(cache_docs)
            if cache_docs:
                merged = self._merge_with_documents(local_summary["raw_items"], [doc.model_dump() for doc in cache_docs], destination)
                state.knowledge_summary = merged
                regap = self.gap_detector.evaluate(state.knowledge_summary, state.profile)
                state.knowledge_gap = KnowledgeGapInfo(**regap.model_dump())
                gap = regap

            if gap.has_gap:
                batch = self.external_enrichment.enrich(destination=destination, dimensions=gap.missing_dimensions or dimensions or ["景点"], user_query=state.user_request)
                enrichment.used_external_enrichment = bool(batch.documents)
                enrichment.temporary_documents = len(batch.documents)
                enrichment.warnings.extend(batch.warnings)
                if batch.documents:
                    self.cache.upsert_many(batch.documents)
                    merged = self._merge_with_documents(
                        local_summary["raw_items"],
                        [doc.model_dump() for doc in batch.documents] + [doc.model_dump() for doc in cache_docs],
                        destination,
                    )
                    state.knowledge_summary = merged
                    enrichment.long_term_upserts = self.upsert_service.upsert_documents(batch.documents)

        state.knowledge_enrichment = enrichment
        state.add_log(
            "[Destination] Retrieved {} local chunks for {}, gap={}, cache_hit={}, external={}".format(
                len(local_raw_items),
                destination,
                state.knowledge_gap.has_gap,
                state.knowledge_enrichment.cache_hit,
                state.knowledge_enrichment.used_external_enrichment,
            )
        )
        return state

    def _merge_with_documents(
        self,
        base_items: List[Dict],
        external_documents: List[Dict],
        destination: str,
    ) -> KnowledgeSummary:
        merged_items: List[Dict] = []
        for item in base_items:
            merged_items.append(
                {
                    **item,
                    "source_type": item.get("source_type", "local"),
                }
            )

        for doc in external_documents:
            merged_items.append(
                {
                    "source": doc.get("source", "external"),
                    "title": doc.get("title", ""),
                    "content": doc.get("content", ""),
                    "score": doc.get("confidence", 0.6),
                    "tags": doc.get("tags", []),
                    "source_type": doc.get("source_type", "external"),
                    "destination": doc.get("destination", destination),
                    "category": doc.get("category", "general"),
                    "chunk_id": doc.get("title", "external"),
                }
            )

        summarized = self.retriever.summarize_items(merged_items, destination=destination)
        return KnowledgeSummary(
            destination=destination,
            highlights=summarized["highlights"],
            seasonal_tips=summarized["seasonal_tips"],
            themed_suggestions=summarized["themed_suggestions"],
            rainy_day_options=summarized["rainy_day_options"],
            cautions=summarized["cautions"],
            raw_items=[KnowledgeItem(**item) for item in summarized["raw_items"]],
            source_breakdown=summarized.get("source_breakdown", {}),
        )
