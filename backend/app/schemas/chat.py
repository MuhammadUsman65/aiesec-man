from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"


class ChatMessage(BaseModel):
    """A single message inside a conversation."""
    role: MessageRole
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ChatRequest(BaseModel):
    """
    What the frontend sends when the user asks a question.
    session_id is optional. If it's missing, we start a brand new chat.
    If it's provided, we continue an existing one, so the model has memory
    of earlier messages in that same conversation.
    """
    message: str = Field(..., min_length=1, max_length=2000)
    session_id: Optional[str] = None


class SourceChunk(BaseModel):
    """
    A piece of a document that was used to answer the question.
    We send this back so the frontend can show where the answer came from.
    This is also part of your guardrails story: if an answer has no source
    chunks behind it, that's a signal it might not be grounded in your data.
    """
    document_name: str
    chunk_text: str
    score: float  # how relevant this chunk was to the question, 0 to 1


class ChatResponse(BaseModel):
    """What we send back to the frontend after processing a message."""
    session_id: str
    reply: str
    sources: list[SourceChunk] = []
    is_handoff: bool = False  # True when we sent the "contact your Regional Leadership body" message instead of a real answer


class ChatSessionSummary(BaseModel):
    """
    A lightweight summary of one chat session, used for the sidebar list
    of past chats, similar to Claude's chat history sidebar.
    No full message list here, just enough to show a clickable entry.
    """
    session_id: str
    title: str  # usually auto-generated from the first user message
    created_at: datetime
    updated_at: datetime


class ChatSessionDetail(BaseModel):
    """
    Full detail of one chat session, including every message.
    Used when a user clicks into a past chat and needs to see the whole thing.
    """
    session_id: str
    title: str
    created_at: datetime
    messages: list[ChatMessage]