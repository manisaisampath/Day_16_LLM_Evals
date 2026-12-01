import os
import sys
from pathlib import Path

# Use an environment variable in CI, with the local path as fallback.
DAY12_PROJECT = Path(
    os.getenv("DAY12_PROJECT_PATH", r"C:\Day_12_RAG")
)

if not DAY12_PROJECT.exists():
    raise FileNotFoundError(
        f"Day 12 RAG project not found: {DAY12_PROJECT}"
    )

if str(DAY12_PROJECT) not in sys.path:
    sys.path.insert(0, str(DAY12_PROJECT))

from rag_assistant import retrieve, answer
from config import MAX_COSINE_DISTANCE


def evaluate_rag_question(question):
    """Evaluate a question using the existing Day 12 RAG system."""

    retrieved_chunks = retrieve(question)

    relevant_chunks = [
        chunk for chunk in retrieved_chunks
        if chunk["distance"] <= MAX_COSINE_DISTANCE
    ]

    generated_answer = answer(question)

    return {
        "question": question,
        "answer": generated_answer,
        "contexts": [
            chunk["text"] for chunk in relevant_chunks
        ],
        "sources": [
            chunk["metadata"]["source"]
            for chunk in relevant_chunks
        ],
        "retrieved_count": len(retrieved_chunks),
        "relevant_count": len(relevant_chunks)
    }