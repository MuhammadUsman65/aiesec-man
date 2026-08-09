"""
HTTP endpoint for uploading documents to be indexed into the RAG
pipeline.
"""

import shutil
import uuid
from pathlib import Path

from fastapi import APIRouter, HTTPException, UploadFile

from app.schemas.document import DocumentStatus, DocumentUploadResponse
from app.services.ingestion_service import ingest_document

router = APIRouter(prefix="/documents", tags=["documents"])

_RAW_DIR = Path("data/raw")
_ALLOWED_EXTENSIONS = {".pdf", ".txt"}


@router.post("/upload", response_model=DocumentUploadResponse)
def upload_document(file: UploadFile):
    """
    Accepts a document upload, saves it to data/raw/, then runs it
    through the ingestion pipeline (extract text, chunk, embed, store).
    Processing happens synchronously here since your documents are
    small. For much larger files or heavier traffic, you'd eventually
    move this to a background task instead of making the caller wait.
    """
    suffix = Path(file.filename).suffix.lower()
    if suffix not in _ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{suffix}'. Allowed: {', '.join(_ALLOWED_EXTENSIONS)}",
        )

    _RAW_DIR.mkdir(parents=True, exist_ok=True)
    destination = _RAW_DIR / file.filename

    # Stream the upload straight to disk instead of loading it all into
    # memory at once, kinder to RAM on a free hosting tier for bigger files.
    with destination.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    document_id = str(uuid.uuid4())

    try:
        chunk_count = ingest_document(destination)
    except ValueError as e:
        # process_document raises ValueError for things like "no
        # extractable text found", surface that clearly instead of a
        # generic 500 error.
        raise HTTPException(status_code=422, detail=str(e))

    status = DocumentStatus.READY if chunk_count > 0 else DocumentStatus.FAILED

    return DocumentUploadResponse(document_id=document_id, filename=file.filename, status=status)