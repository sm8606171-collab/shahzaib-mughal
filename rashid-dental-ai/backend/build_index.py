"""
Run this manually (or as a Render build-time step) to pre-build the FAISS
index from the markdown knowledge base, so the first request after deploy
doesn't pay the embedding cost.

Usage:
    python build_index.py
"""
from app.rag.pipeline import RagPipeline

if __name__ == "__main__":
    pipeline = RagPipeline()
    pipeline.build_index()
    print(f"Index built with {len(pipeline.store.chunks)} chunks -> {pipeline.store.index_dir}")
