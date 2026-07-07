import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.pdf_processor import Chunk
from src import llm


def test_build_context_includes_source_and_page():
    chunks = [
        (Chunk(text="hello world", source="doc.pdf", page=3, chunk_id="x"), 0.9),
    ]
    context = llm.build_context(chunks)
    assert "doc.pdf" in context
    assert "page 3" in context
    assert "hello world" in context


def test_build_prompt_includes_history_and_question():
    history = [{"question": "What is X?", "answer": "X is Y.", "sources": []}]
    prompt = llm.build_prompt("What about Z?", context="some context", history=history)
    assert "What is X?" in prompt
    assert "X is Y." in prompt
    assert "What about Z?" in prompt
    assert "some context" in prompt


def test_build_prompt_handles_no_history():
    prompt = llm.build_prompt("First question?", context="ctx", history=[])
    assert "no previous turns" in prompt
