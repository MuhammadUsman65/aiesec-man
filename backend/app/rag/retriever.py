"""
Sits between the raw vector store and the rest of the app.

vector_store.py knows how to store chunks and do a raw similarity
search. This file adds RAG-specific logic on top of that: dropping
matches that aren't actually relevant enough to trust, and formatting
the surviving chunks into one block of context text ready to hand to
the LLM.
"""

from app.rag.vector_store import search

MIN_RELEVANCE_SCORE = 0.5


def retrieve(question: str, n_results: int = 6) -> list[dict]:
    """
    Searches the vector store for chunks relevant to `question`, then
    drops anything scoring below MIN_RELEVANCE_SCORE.

    n_results raised from 4 to 6: with 13+ documents now in the
    collection, there's more competition for the top spots, a relevant
    clause could get pushed just outside the top 4. More candidates
    gives the LLM a fuller picture to synthesize a complete answer from.
    """
    results = search(question, n_results=n_results)
    return [r for r in results if r["score"] >= MIN_RELEVANCE_SCORE]


def format_context(chunks: list[dict]) -> str:
    """
    Turns a list of retrieved chunks into one plain text block, each
    one labeled with its source document, ready to insert into an LLM
    prompt.
    """
    blocks = [
        f"[Source: {chunk['document_name']}]\n{chunk['chunk_text']}"
        for chunk in chunks
    ]
    return "\n\n".join(blocks)