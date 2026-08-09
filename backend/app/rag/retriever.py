"""
Sits between the raw vector store and the rest of the app.

vector_store.py knows how to store chunks and do a raw similarity
search. This file adds RAG-specific logic on top of that: dropping
matches that aren't actually relevant enough to trust, and formatting
the surviving chunks into one block of context text ready to hand to
the LLM.
"""

from app.rag.vector_store import search

# Chunks scoring below this are treated as "not relevant enough to
# trust". This number matters a lot for answer quality. Too low, and
# the bot will try to answer using barely related content, leading to
# bad or made up answers. Too high, and it'll refuse to answer things
# it actually has good information on. 0.5 is a reasonable starting
# point based on the scores we just saw in testing, we'll tune this
# for real once more questions get tested in Phase 7.
MIN_RELEVANCE_SCORE = 0.5


def retrieve(question: str, n_results: int = 4) -> list[dict]:
    """
    Searches the vector store for chunks relevant to `question`, then
    drops anything scoring below MIN_RELEVANCE_SCORE.

    Returns the same shape as vector_store.search() (chunk_text,
    document_name, score), just filtered.

    Can return an empty list, and that's an important, expected case,
    not a bug. An empty list means nothing in the document library was
    actually relevant to the question. That's the main signal the chat
    service will use later to decide whether to send the "contact your
    Regional Leadership body" handoff message instead of guessing.
    """
    results = search(question, n_results=n_results)
    return [r for r in results if r["score"] >= MIN_RELEVANCE_SCORE]


def format_context(chunks: list[dict]) -> str:
    """
    Turns a list of retrieved chunks into one plain text block, each
    one labeled with its source document, ready to insert into an LLM
    prompt.

    Example output:
        [Source: GDPR Sub-Document.pdf]
        <chunk text>

        [Source: GDPR Sub-Document.pdf]
        <chunk text>
    """
    blocks = [
        f"[Source: {chunk['document_name']}]\n{chunk['chunk_text']}"
        for chunk in chunks
    ]
    return "\n\n".join(blocks)