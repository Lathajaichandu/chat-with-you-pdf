import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.pdf_processor import chunk_text


def test_short_text_returns_single_chunk():
    text = "This is a short piece of text."
    chunks = chunk_text(text, chunk_size=800, overlap=120)
    assert len(chunks) == 1
    assert chunks[0] == text


def test_long_text_splits_into_multiple_chunks():
    text = "word " * 1000  # ~5000 chars
    chunks = chunk_text(text, chunk_size=800, overlap=120)
    assert len(chunks) > 1
    for c in chunks:
        assert len(c) <= 800 + 1  # allow rounding to word boundary


def test_chunks_do_not_split_words_awkwardly():
    text = "alpha beta gamma delta epsilon " * 50
    chunks = chunk_text(text, chunk_size=100, overlap=20)
    for c in chunks:
        assert not c.startswith(" ")
        assert not c.endswith(" ")


def test_empty_text_returns_empty_list_or_single_empty():
    chunks = chunk_text("", chunk_size=800, overlap=120)
    assert chunks in ([], [""])
