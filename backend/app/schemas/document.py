"""
Pydantic schemas for document ingestion.
These define what happens around uploading a document to be indexed.
"""

from datetime import datetime
from enum import Enum
from pydantic import BaseModel


class DocumentStatus(str, Enum):
    """
    Tracks where a document is in the ingestion pipeline.
    Reading, chunking, embedding, and storing a file isn't instant for
    larger files, so the frontend can show real status instead of assuming
    a document is ready the moment it's uploaded.
    """
    PENDING = "pending"
    PROCESSING = "processing"
    READY = "ready"
    FAILED = "failed"


class DocumentUploadResponse(BaseModel):
    """Returned immediately after a document is uploaded, before processing finishes."""
    document_id: str
    filename: str
    status: DocumentStatus


class DocumentInfo(BaseModel):
    """Used when listing all documents that have been uploaded and indexed so far."""
    document_id: str
    filename: str
    status: DocumentStatus
    chunk_count: int = 0
    uploaded_at: datetime