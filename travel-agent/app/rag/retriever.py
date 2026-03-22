from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.config import DEFAULT_TOP_K, VECTOR_STORE_DIR
from app.rag.ingest import embed_text, ingest_knowledge_base

try:
    from langchain_community.vectorstores import FAISS  # type: ignore
except Exception:  # pragma: no cover
    FAISS = None


class LocalVectorRetriever:
    """Local retriever with JSON fallback vector store and cleaned summarization."""

    def __init__(self, index_path: Optional[Path] = None) -> None:
        self.index_path = index_path or VECTOR_STORE_DIR / "mock_faiss_index.json"
        if not self.index_path.exists():
            ingest_knowledge_base()
        self._index = json.loads(self.index_path.read_text(encoding="utf-8"))

    @staticmethod
    def _dot(a: List[float], b: List[float]) -> float:
        return round(sum(x * y for x, y in zip(a, b)), 6)

    @staticmethod
    def _chunk_order(item: Dict[str, Any]) -> int:
        chunk_id = item.get("chunk_id", "")
        try:
            return int(str(chunk_id).rsplit("-", 1)[-1])
        except (TypeError, ValueError):
            return 0

    @staticmethod
    def _clean_markdown(text: str) -> str:
        text = re.sub(r"#+\s*", "", text)
        text = re.sub(r"`+", "", text)
        text = re.sub(r"\*\*?", "", text)
        text = text.replace("旅行知识库", "")
        text = re.sub(r"\s+", " ", text)
        text = text.replace(" - ", "。")
        text = re.sub(r"\b(\S+)\s+\1\b", r"\1", text)
        return text.strip()

    @staticmethod
    def _split_sentences(text: str) -> List[str]:
        text = LocalVectorRetriever._clean_markdown(text)
        raw_sentences = re.split(r"[。！？；\n]", text)
        sentences: List[str] = []
        for sentence in raw_sentences:
            sentence = sentence.strip(" -,:;，、")
            if len(sentence) < 8:
                continue
            if sentence.count(" ") > 18:
                continue
            if sentence.startswith("涉及热门展馆") and "要注意" not in sentence:
                continue
            if sentence not in sentences:
                sentences.append(sentence)
        return sentences

    @staticmethod
    def _dedupe(items: List[str], limit: int) -> List[str]:
        seen = set()
        result: List[str] = []
        for item in items:
            normalized = re.sub(r"\s+", "", item)
            if normalized in seen:
                continue
            seen.add(normalized)
            result.append(item)
            if len(result) >= limit:
                break
        return result

    def retrieve(self, query: str, top_k: int = DEFAULT_TOP_K, destination: Optional[str] = None) -> List[Dict[str, Any]]:
        query_embedding = embed_text(query)
        scored: List[Dict[str, Any]] = []
        for item in self._index["items"]:
            if destination and destination not in str(item.get("title")) and destination not in str(item.get("destination", "")) and destination not in item["content"]:
                continue
            score = self._dot(query_embedding, item["embedding"])
            scored.append({**item, "score": score})
        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:top_k]

    def summarize(self, query: str, destination: Optional[str] = None, top_k: int = DEFAULT_TOP_K) -> Dict[str, Any]:
        items = self.retrieve(query=query, top_k=top_k, destination=destination)
        return self.summarize_items(items, destination=destination)

    def summarize_items(self, items: List[Dict[str, Any]], destination: Optional[str] = None) -> Dict[str, Any]:
        grouped: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        for item in items:
            grouped[item["source"]].append(item)

        merged_texts: List[str] = []
        for source_items in grouped.values():
            ordered = sorted(source_items, key=self._chunk_order)
            merged_texts.append(" ".join(self._clean_markdown(item["content"]) for item in ordered))

        highlights: List[str] = []
        seasonal: List[str] = []
        themed: List[str] = []
        rainy: List[str] = []
        cautions: List[str] = []

        for merged in merged_texts:
            for sentence in self._split_sentences(merged):
                if any(token in sentence for token in ["季节", "6月", "春秋", "初夏", "梅雨"]):
                    seasonal.append(sentence)
                elif any(token in sentence for token in ["雨天", "室内", "下雨"]):
                    rainy.append(sentence)
                elif any(token in sentence for token in ["动漫", "美食", "亲子", "历史", "玩法", "推荐", "博物馆"]):
                    themed.append(sentence)
                elif any(token in sentence for token in ["注意", "预约", "排队", "礼仪", "复杂", "避开"]):
                    cautions.append(sentence)
                else:
                    highlights.append(sentence)

        cleaned_raw_items = []
        for item in items:
            cleaned_raw_items.append(
                {
                    **item,
                    "content": self._clean_markdown(item["content"])[:240],
                }
            )

        source_breakdown: Dict[str, int] = defaultdict(int)
        for item in items:
            source_breakdown[str(item.get("source_type", "local"))] += 1

        return {
            "destination": destination,
            "highlights": self._dedupe(highlights or themed, 5),
            "seasonal_tips": self._dedupe(seasonal, 4),
            "themed_suggestions": self._dedupe(themed, 6),
            "rainy_day_options": self._dedupe(rainy, 4),
            "cautions": self._dedupe(cautions, 4),
            "raw_items": cleaned_raw_items,
            "source_breakdown": dict(source_breakdown),
        }
