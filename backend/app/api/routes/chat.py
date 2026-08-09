"""
HTTP endpoints for the chat feature: sending a message (starting or
continuing a session), listing past sessions, and fetching one
session's full detail.
"""

from fastapi import APIRouter, HTTPException

from app.schemas.chat import ChatRequest, ChatResponse, ChatSessionDetail, ChatSessionSummary
from app.services.chat_service import get_session, list_sessions, send_message

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
def post_chat_message(request: ChatRequest):
    """
    Sends a user message and gets a reply back. If request.session_id
    is missing, this starts a brand new chat session (like clicking
    "new chat" in Claude). If it's provided, the message continues
    that session with full conversation context.
    """
    return send_message(session_id=request.session_id, message=request.message)


@router.get("/sessions", response_model=list[ChatSessionSummary])
def get_chat_sessions():
    """Returns every chat session, most recently active first, for the sidebar list."""
    return list_sessions()


@router.get("/sessions/{session_id}", response_model=ChatSessionDetail)
def get_chat_session(session_id: str):
    """Returns the full message history for one chat session."""
    session = get_session(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Chat session not found.")
    return session