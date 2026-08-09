"""
Reads uploaded documents off disk and turns them into chunks of text,
ready to be embedded and stored in the vector database.

Supported file types for now: .txt and .pdf.
"""

from pathlib import Path
import pymupdf

from app.rag.chunker import chunk_text
from app.rag.vector_store import add_chunks, delete_by_document


def _extract_text(file_path: Path) -> str:
    """
    Reads the raw text out of a file, regardless of type.
    This is the only function that needs to know about file formats.
    """
    suffix = file_path.suffix.lower()

    if suffix == ".txt":
        return file_path.read_text(encoding="utf-8", errors="ignore")

    if suffix == ".pdf":
        doc = pymupdf.open(file_path)
        return "\n\n".join(page.get_text() for page in doc)

    raise ValueError(f"Unsupported file type: {suffix}")


def process_document(file_path: Path) -> list[str]:
    """Full pipeline for one document: read it, then split it into chunks."""
    raw_text = _extract_text(file_path)

    if not raw_text.strip():
        raise ValueError(f"No extractable text found in {file_path.name}")

    return chunk_text(raw_text)


def ingest_document(file_path: Path) -> int:
    """
    Full ingestion pipeline for one document: read, chunk, embed, store.
    Clears out any existing chunks for this exact filename first, so
    calling this twice on the same file replaces its chunks instead of
    duplicating them, safe to re-run any time.
    """
    chunks = process_document(file_path)
    delete_by_document(document_name=file_path.name)
    return add_chunks(document_name=file_path.name, chunks=chunks)


def ingest_all_documents(directory: Path = Path("data/raw")) -> dict[str, int]:
    """
    Ingests every supported file (.pdf, .txt) found directly inside
    `directory`. Returns {filename: chunk_count}, so you can see
    exactly what got indexed, and easily spot anything that failed.
    Safe to run repeatedly, already-ingested files just get cleanly
    replaced instead of duplicated.
    """
    results = {}
    supported_files = sorted(
        p for p in directory.iterdir()
        if p.is_file() and p.suffix.lower() in {".pdf", ".txt"}
    )

    if not supported_files:
        print(f"No .pdf or .txt files found in {directory}")
        return results

    for file_path in supported_files:
        try:
            chunk_count = ingest_document(file_path)
            results[file_path.name] = chunk_count
            print(f"OK   {file_path.name}: {chunk_count} chunks")
        except ValueError as e:
            results[file_path.name] = 0
            print(f"FAIL {file_path.name}: {e}")

    return results