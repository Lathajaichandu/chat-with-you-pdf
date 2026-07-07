"""
FAISS-backed vector store for semantic search over PDF chunks.

Author: Bhanu Jai Chandu
"""
from typing import List, Tuple
import numpy as np
import faiss

from src.pdf_processor import Chunk


class VectorStore:
    def __init__(self, embedding_model: str, model=None):
        """
        Args:
            embedding_model: name of the SentenceTransformer model to load.
            model: optional pre-instantiated embedding model, useful for
                injecting a lightweight fake model in unit tests so they
                don't require downloading a real model from the internet.
        """
        if model is not None:
            self.model = model
        else:
            # Imported lazily so environments/tests that inject a fake model
            # (see tests/test_vector_store.py) don't need the heavy
            # sentence-transformers + torch dependency installed.
            from sentence_transformers import SentenceTransformer
            self.model = SentenceTransformer(embedding_model)
        self.index = None
        self.chunks: List[Chunk] = []

    def build(self, chunks: List[Chunk]) -> None:
        """Embed all chunks and build a fresh FAISS index."""
        self.chunks = chunks
        if not chunks:
            self.index = None
            return

        texts = [c.text for c in chunks]
        embeddings = self.model.encode(texts, convert_to_numpy=True, show_progress_bar=False)
        embeddings = embeddings.astype("float32")
        faiss.normalize_L2(embeddings)

        dim = embeddings.shape[1]
        self.index = faiss.IndexFlatIP(dim)  # cosine similarity via normalized inner product
        self.index.add(embeddings)

    def is_ready(self) -> bool:
        return self.index is not None and len(self.chunks) > 0

    def search(self, query: str, top_k: int) -> List[Tuple[Chunk, float]]:
        """Return the top_k most relevant chunks with similarity scores."""
        if not self.is_ready():
            return []

        query_vec = self.model.encode([query], convert_to_numpy=True).astype("float32")
        faiss.normalize_L2(query_vec)

        scores, indices = self.index.search(query_vec, min(top_k, len(self.chunks)))
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx == -1:
                continue
            results.append((self.chunks[idx], float(score)))
        return results
