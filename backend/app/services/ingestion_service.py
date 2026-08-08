"""
Reads uploaded documents off disk and turns them into chunks of text,
ready to be embedded in Phase 4.

Supported file types for now: .txt and .pdf. Adding .docx later just
means adding one more branch to _extract_text, nothing else changes.

Note on the PDF library choice: we use pymupdf here instead of pypdf.
Testing against a real AIESEC document showed pypdf frequently drops
spaces between words at line and column boundaries (e.g. "for the"
becomes "forthe"), which quietly damages embedding quality later.
pymupdf extracted the same document cleanly.
"""

from pathlib import Path
import pymupdf

from app.rag.chunker import chunk_text


def _extract_text(file_path: Path) -> str:
    """
    Reads the raw text out of a file, regardless of type.
    This is the only function that needs to know about file formats.
    Everything downstream just works with plain text and doesn't care
    where it came from.
    """
    suffix = file_path.suffix.lower()

    if suffix == ".txt":
        return file_path.read_text(encoding="utf-8", errors="ignore")

    if suffix == ".pdf":
        doc = pymupdf.open(file_path)
        # get_text() on each page preserves spacing correctly, unlike
        # some other PDF libraries. We join pages with a blank line so
        # a page break doesn't accidentally merge into the chunking step
        # as one continuous run-on paragraph.
        return "\n\n".join(page.get_text() for page in doc)

    raise ValueError(f"Unsupported file type: {suffix}")


def process_document(file_path: Path) -> list[str]:
    """
    Full pipeline for one document: read it, then split it into chunks.
    Returns a plain list of chunk strings. Phase 4 takes this list and
    turns each chunk into a vector for the vector store.
    """
    raw_text = _extract_text(file_path)

    if not raw_text.strip():
        raise ValueError(f"No extractable text found in {file_path.name}")

    return chunk_text(raw_text)

from app.rag.vector_store import add_chunks


def ingest_document(file_path: Path) -> int:
    """
    Full ingestion pipeline: read a document, split it into chunks,
    embed those chunks, and store them in the vector database.
    Returns how many chunks were stored.
    """
    chunks = process_document(file_path)
    return add_chunks(document_name=file_path.name, chunks=chunks)