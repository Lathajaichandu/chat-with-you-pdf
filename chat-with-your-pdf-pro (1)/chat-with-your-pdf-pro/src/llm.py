"""
LLM wrapper around Google Gemini (using the current `google-genai` SDK).

Gemini was chosen over OpenAI for this project because it offers a free
usage tier, which makes the app easy for anyone (recruiters included!) to
run without paying for API credits.

Author: Bhanu Jai Chandu
"""
from typing import List, Tuple
from google import genai

from src.pdf_processor import Chunk
from src import config

SYSTEM_INSTRUCTIONS = """You are a precise assistant that answers questions using ONLY the
provided document excerpts. Rules:
1. Base your answer strictly on the given context. If the answer is not in the context,
   say you could not find it in the uploaded documents.
2. After every claim, cite the source using the format (source: <filename>, page <page>).
3. If multiple documents are relevant, cite each one you used.
4. Keep answers concise and well structured. Use bullet points for lists.
"""


def _get_client() -> "genai.Client":
    return genai.Client(api_key=config.GEMINI_API_KEY)


def build_context(results: List[Tuple[Chunk, float]]) -> str:
    """Turn retrieved chunks into a labeled context block for the prompt."""
    blocks = []
    for chunk, score in results:
        blocks.append(
            f"[source: {chunk.source}, page {chunk.page}]\n{chunk.text}"
        )
    return "\n\n---\n\n".join(blocks)


def build_prompt(question: str, context: str, history: List[dict]) -> str:
    history_text = ""
    if history:
        turns = []
        for turn in history[-6:]:  # keep last 6 turns for context window efficiency
            turns.append(f"User: {turn['question']}\nAssistant: {turn['answer']}")
        history_text = "\n\n".join(turns)

    return f"""{SYSTEM_INSTRUCTIONS}

Conversation so far:
{history_text or '(no previous turns)'}

Document excerpts:
{context or '(no relevant excerpts found)'}

Current question: {question}

Answer:"""


def generate_answer(question: str, results: List[Tuple[Chunk, float]], history: List[dict]) -> str:
    """Call Gemini with retrieved context and return the generated answer."""
    if not config.GEMINI_API_KEY:
        return (
            "⚠️ No GEMINI_API_KEY configured. Add one to your `.env` file to enable answers. "
            "You can get a free key at https://aistudio.google.com/app/apikey"
        )

    context = build_context(results)
    prompt = build_prompt(question, context, history)

    client = _get_client()
    response = client.models.generate_content(
        model=config.GEMINI_MODEL,
        contents=prompt,
    )
    return response.text.strip()
