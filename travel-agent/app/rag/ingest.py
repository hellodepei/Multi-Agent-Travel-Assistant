from __future__ import annotations

import json
import math
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.config import DEFAULT_EMBEDDING_DIM, KNOWLEDGE_BASE_DIR, VECTOR_STORE_DIR


def load_documents(knowledge_dir: Optional[Path] = None) -> List[Dict[str, Any]]:
    knowledge_dir = knowledge_dir or KNOWLEDGE_BASE_DIR
    docs: List[Dict[str, Any]] = []
    for path in sorted(knowledge_dir.rglob("*")):
        if path.is_dir() or path.suffix.lower() not in {".md", ".txt", ".json"}:
            continue
        if path.suffix.lower() == ".json":
            content = json.loads(path.read_text(encoding="utf-8"))
            docs.append(
                {
                    "source": path.name,
                    "title": content.get("title", path.stem),
                    "destination": content.get("destination", path.stem),
                    "category": content.get("category", "general"),
                    "tags": content.get("tags", []),
                    "content": "{} {}".format(content.get("summary", ""), content.get("content", "")).strip(),
                    "metadata": content,
                }
            )
        else:
            docs.append(
                {
                    "source": path.name,
                    "title": path.stem,
                    "destination": path.stem,
                    "category": "general",
                    "tags": [],
                    "content": path.read_text(encoding="utf-8"),
                    "metadata": {},
                }
            )
    return docs


def split_documents(documents: List[Dict[str, Any]], chunk_size: int = 320) -> List[Dict[str, Any]]:
    chunks: List[Dict[str, Any]] = []
    for doc in documents:
        content = re.sub(r"\s+", " ", doc["content"]).strip()
        start = 0
        index = 0
        while start < len(content):
            piece = content[start : start + chunk_size]
            chunks.append(
                {
                    "source": doc["source"],
                    "title": doc["title"],
                    "destination": doc.get("destination"),
                    "category": doc.get("category", "general"),
                    "tags": doc.get("tags", []),
                    "chunk_id": f"{doc['title']}-{index}",
                    "content": piece,
                }
            )
            start += max(80, chunk_size - 60)
            index += 1
    return chunks


def _tokenize(text: str) -> List[str]:
    return re.findall(r"[\u4e00-\u9fff]{1,4}|[a-zA-Z0-9]+", text.lower())


def embed_text(text: str, dim: int = DEFAULT_EMBEDDING_DIM) -> List[float]:
    counts = Counter(_tokenize(text))
    vector = [0.0] * dim
    for token, count in counts.items():
        bucket = hash(token) % dim
        vector[bucket] += float(count)
    norm = math.sqrt(sum(v * v for v in vector)) or 1.0
    return [round(v / norm, 6) for v in vector]


def build_index(chunks: List[Dict[str, Any]]) -> Dict[str, Any]:
    return {
        "embedding_dim": DEFAULT_EMBEDDING_DIM,
        "items": [{**chunk, "embedding": embed_text(chunk["content"])} for chunk in chunks],
    }


def save_index(index: Dict[str, Any], output_dir: Optional[Path] = None) -> Path:
    output_dir = output_dir or VECTOR_STORE_DIR
    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / "mock_faiss_index.json"
    target.write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")
    return target


def ingest_knowledge_base() -> Path:
    docs = load_documents()
    chunks = split_documents(docs)
    index = build_index(chunks)
    return save_index(index)


if __name__ == "__main__":
    index_path = ingest_knowledge_base()
    print(f"Index created at: {index_path}")
