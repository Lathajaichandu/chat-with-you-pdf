import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
from src.vector_store import VectorStore
from src.pdf_processor import Chunk


class FakeEmbeddingModel:
    """Deterministic fake embedding model so tests don't need to download
    a real SentenceTransformer model (no internet access in CI sandbox)."""

    VOCAB = {
        "cat": [1, 0, 0],
        "dog": [0, 1, 0],
        "car": [0, 0, 1],
    }

    def encode(self, texts, convert_to_numpy=True, show_progress_bar=False):
        vectors = []
        for text in texts:
            vec = np.zeros(3)
            for word, embedding in self.VOCAB.items():
                if word in text.lower():
                    vec += np.array(embedding, dtype="float32")
            if not vec.any():
                vec = np.array([0.1, 0.1, 0.1])
            vectors.append(vec)
        return np.array(vectors, dtype="float32")


def make_store():
    chunks = [
        Chunk(text="I have a pet cat", source="a.pdf", page=1, chunk_id="a::p1::c0"),
        Chunk(text="I have a pet dog", source="a.pdf", page=2, chunk_id="a::p2::c0"),
        Chunk(text="I drive a car", source="b.pdf", page=1, chunk_id="b::p1::c0"),
    ]
    store = VectorStore(embedding_model="fake", model=FakeEmbeddingModel())
    store.build(chunks)
    return store


def test_store_is_ready_after_build():
    store = make_store()
    assert store.is_ready()


def test_empty_build_is_not_ready():
    store = VectorStore(embedding_model="fake", model=FakeEmbeddingModel())
    store.build([])
    assert not store.is_ready()


def test_search_returns_most_relevant_chunk_first():
    store = make_store()
    results = store.search("tell me about my cat", top_k=1)
    assert len(results) == 1
    top_chunk, score = results[0]
    assert top_chunk.source == "a.pdf"
    assert top_chunk.page == 1


def test_search_respects_top_k():
    store = make_store()
    results = store.search("cat dog car", top_k=2)
    assert len(results) == 2
