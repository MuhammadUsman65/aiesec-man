"""
Wraps ChromaDB: stores document chunks as vectors, and searches them
by meaning when a user asks a question.

ChromaDB runs embedded inside this same Python process, no separate
server to host, and persists to a local folder on disk (data/chroma).
"""

import uuid
import chromadb

from app.rag.embeddings import embed_texts

_CHROMA_PATH = "data/chroma"
_COLLECTION_NAME = "aiesec_documents"

# One shared client and collection for the whole app's lifetime.
# Creating these has some overhead, so we do it once at import time,
# not on every single request.
_client = chromadb.PersistentClient(path=_CHROMA_PATH)
_collection = _client.get_or_create_collection(name=_COLLECTION_NAME)


def add_chunks(document_name: str, chunks: list[str]) -> int:
    """
    Embeds a list of text chunks and stores them in the vector database,
    tagged with which document they came from.
    Returns how many chunks were stored.
    """
    if not chunks:
        return 0

    vectors = embed_texts(chunks)

    # Chroma needs a unique string id per stored entry. We generate
    # random ones since nothing else needs to reference a specific
    # chunk by id right now.
    ids = [str(uuid.uuid4()) for _ in chunks]
    metadatas = [{"document_name": document_name} for _ in chunks]

    _collection.add(
        ids=ids,
        embeddings=vectors,
        documents=chunks,
        metadatas=metadatas,
    )

    return len(chunks)


def search(query: str, n_results: int = 4) -> list[dict]:
    """
    Embeds the user's question, then finds the n_results most similar
    chunks stored in the vector database.

    Returns a list of dicts, each with chunk_text, document_name, score.
    score is between 0 and 1, higher means more relevant. This feeds
    directly into the SourceChunk schema from Phase 2, and into the
    guardrails and confidence logic we'll build in Phase 7.
    """
    query_vector = embed_texts([query])[0]

    results = _collection.query(
        query_embeddings=[query_vector],
        n_results=n_results,
    )

    # Chroma nests results in an outer list, one entry per query we sent.
    # We only sent one query, so we always read index 0.
    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    output = []
    for doc_text, metadata, distance in zip(documents, metadatas, distances):
        # Chroma's raw distance is "smaller number = more similar".
        # We convert it into a 0 to 1 similarity score instead, which is
        # more intuitive to reason about and to threshold against later.
        score = 1 / (1 + distance)

        output.append({
            "chunk_text": doc_text,
            "document_name": metadata["document_name"],
            "score": score,
        })

    return output

def delete_by_document(document_name: str) -> None:
    """
    Removes every stored chunk belonging to one document. Used before
    re-ingesting a file, so re-running ingestion on the same document
    (say, after fixing a typo and re-exporting the PDF) replaces its
    old chunks instead of duplicating them.
    """
    _collection.delete(where={"document_name": document_name})