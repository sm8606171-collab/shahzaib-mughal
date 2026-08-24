"""
FAISS-backed vector store with on-disk persistence (index + chunk metadata).
Uses inner-product search over L2-normalized vectors (== cosine similarity).
"""
import os
import json
import faiss
import numpy as np

from app.rag.chunker import Chunk


class VectorStore:
    def __init__(self, index_dir: str):
        self.index_dir = index_dir
        self.index_path = os.path.join(index_dir, "kb.index")
        self.meta_path = os.path.join(index_dir, "kb_meta.json")
        self.index: faiss.Index | None = None
        self.chunks: list[Chunk] = []

    @staticmethod
    def _normalize(vecs: np.ndarray) -> np.ndarray:
        norms = np.linalg.norm(vecs, axis=1, keepdims=True)
        norms[norms == 0] = 1e-9
        return vecs / norms

    def build(self, vectors: np.ndarray, chunks: list[Chunk]):
        vectors = self._normalize(vectors.astype("float32"))
        dim = vectors.shape[1]
        index = faiss.IndexFlatIP(dim)
        index.add(vectors)
        self.index = index
        self.chunks = chunks

    def save(self):
        os.makedirs(self.index_dir, exist_ok=True)
        faiss.write_index(self.index, self.index_path)
        with open(self.meta_path, "w", encoding="utf-8") as f:
            json.dump(
                [{"chunk_id": c.chunk_id, "file": c.file, "heading": c.heading, "content": c.content} for c in self.chunks],
                f,
                ensure_ascii=False,
                indent=2,
            )

    def load(self) -> bool:
        if not (os.path.exists(self.index_path) and os.path.exists(self.meta_path)):
            return False
        self.index = faiss.read_index(self.index_path)
        with open(self.meta_path, "r", encoding="utf-8") as f:
            raw = json.load(f)
        self.chunks = [Chunk(**item) for item in raw]
        return True

    def search(self, query_vector: np.ndarray, top_k: int = 4) -> list[tuple[Chunk, float]]:
        if self.index is None:
            raise RuntimeError("Vector store not built/loaded")
        qv = self._normalize(query_vector.astype("float32"))
        scores, idxs = self.index.search(qv, top_k)
        results = []
        for score, idx in zip(scores[0], idxs[0]):
            if idx == -1:
                continue
            results.append((self.chunks[idx], float(score)))
        return results
