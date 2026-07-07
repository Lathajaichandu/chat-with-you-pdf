"""
Chat session manager: ties retrieval + LLM generation together and keeps
track of conversation history plus the sources used for each answer.

Author: Bhanu Jai Chandu
"""
from typing import List, Dict
from src.vector_store import VectorStore
from src import llm, config


class ChatManager:
    def __init__(self, vector_store: VectorStore):
        self.vector_store = vector_store
        self.history: List[Dict] = []

    def ask(self, question: str) -> Dict:
        """Run retrieval + generation for a question, returning answer + sources."""
        results = self.vector_store.search(question, config.TOP_K)
        answer = llm.generate_answer(question, results, self.history)

        sources = [
            {"source": chunk.source, "page": chunk.page, "score": round(score, 3)}
            for chunk, score in results
        ]

        turn = {"question": question, "answer": answer, "sources": sources}
        self.history.append(turn)
        return turn

    def clear(self):
        self.history = []
