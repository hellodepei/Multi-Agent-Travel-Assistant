from __future__ import annotations

from typing import List

from app.config import get_settings
from app.knowledge.schemas import KnowledgeGapResult
from app.state import KnowledgeSummary, TravelProfile


class KnowledgeGapDetector:
    def __init__(self) -> None:
        self.settings = get_settings()

    def evaluate(self, summary: KnowledgeSummary, profile: TravelProfile) -> KnowledgeGapResult:
        raw_items = summary.raw_items
        scores = [item.score for item in raw_items]
        top_score = max(scores) if scores else 0.0
        avg_score = sum(scores) / len(scores) if scores else 0.0
        combined_text = " ".join(
            summary.highlights
            + summary.seasonal_tips
            + summary.themed_suggestions
            + summary.rainy_day_options
            + summary.cautions
        )

        required_dimensions = self._extract_dimensions(profile)
        missing_dimensions = [dimension for dimension in required_dimensions if dimension not in combined_text]

        insufficient_results = len(raw_items) < self.settings.knowledge_gap_min_results
        low_scores = top_score < self.settings.knowledge_gap_score_threshold or avg_score < self.settings.knowledge_gap_score_threshold * 0.85
        low_coverage = len(missing_dimensions) >= max(1, len(required_dimensions) // 2) if required_dimensions else False

        reason_parts: List[str] = []
        if insufficient_results:
            reason_parts.append("local RAG returned too few results")
        if low_scores:
            reason_parts.append("retrieval similarity is below threshold")
        if low_coverage:
            reason_parts.append("retrieved knowledge does not cover important user dimensions")

        has_gap = bool(reason_parts)
        if not has_gap and not combined_text.strip():
            has_gap = True
            reason_parts.append("summary content is too sparse")

        confidence = min(
            1.0,
            max(
                0.05,
                1.0 - (len(missing_dimensions) * 0.12) - (0.5 if insufficient_results else 0.0) - (0.35 if low_scores else 0.0),
            ),
        )
        return KnowledgeGapResult(
            has_gap=has_gap,
            reason="; ".join(reason_parts) if reason_parts else "local knowledge is sufficient",
            missing_dimensions=missing_dimensions,
            confidence=round(confidence, 3),
            top_scores=[round(score, 4) for score in scores[:4]],
        )

    @staticmethod
    def _extract_dimensions(profile: TravelProfile) -> List[str]:
        mapping = {
            "不想太赶": "慢节奏",
            "轻松": "慢节奏",
            "雨天": "雨天",
            "下雨": "雨天",
            "室内": "室内",
            "控制预算": "预算",
        }
        normalized: List[str] = []
        for item in profile.preferences + profile.constraints:
            normalized.append(mapping.get(item, item))
        if profile.pace == "slow":
            normalized.append("慢节奏")
        return list(dict.fromkeys(normalized))
