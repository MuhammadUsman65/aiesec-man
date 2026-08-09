"""
Manages chat sessions and their message history entirely in memory,
no database involved. Sessions live for as long as the server process
runs, and disappear on restart, a deliberate simplification since we
don't need chat history to survive restarts right now.
"""

import uuid
from datetime import datetime, timezone

from app.schemas.chat import ChatMessage, ChatResponse, ChatSessionDetail, ChatSessionSummary
from app.services.rag_service import answer_question

# How many previous messages to include as context for a follow-up
# question. Bounded on purpose, every message included costs tokens on
# every request, and older messages usually matter less than recent
# ones for understanding a follow up.
MAX_HISTORY_MESSAGES = 6

# All chat sessions live in this one dict for the life of the process.
# Key: session_id, value: a dict holding that session's title, timestamps,
# and its list of ChatMessage objects (oldest first).
_sessions: dict[str, dict] = {}


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _make_title(first_message: str) -> str:
    """
    Turns the first user message into a short session title, same idea
    as Claude auto-titling a new chat. Plain truncation, no LLM call
    needed just to make a title.
    """
    title = first_message.strip()
    return title[:50] + ("..." if len(title) > 50 else "")


def create_session(first_message: str) -> str:
    """Creates a new chat session, titled from the first message, returns its id."""
    session_id = str(uuid.uuid4())
    now = _now()
    _sessions[session_id] = {
        "title": _make_title(first_message),
        "created_at": now,
        "updated_at": now,
        "messages": [],
    }
    return session_id


def _save_message(session_id: str, role: str, content: str) -> None:
    session = _sessions[session_id]
    session["messages"].append(ChatMessage(role=role, content=content, timestamp=_now()))
    session["updated_at"] = _now()


def _get_recent_history(session_id: str) -> list[dict]:
    messages = _sessions[session_id]["messages"][-MAX_HISTORY_MESSAGES:]
    return [{"role": m.role.value, "content": m.content} for m in messages]


def send_message(session_id: str | None, message: str) -> ChatResponse:
    """
    Handles one full chat turn:
    1. Create a new session if none was given, or if the given id
       doesn't exist anymore (e.g. the server restarted since it was
       issued, this keeps things graceful instead of crashing).
    2. Save the user's message.
    3. Run the RAG pipeline with recent history for context.
    4. Save the assistant's reply.
    5. Return everything as a ChatResponse.
    """
    if session_id is None or session_id not in _sessions:
        session_id = create_session(first_message=message)
        history = []
    else:
        history = _get_recent_history(session_id)

    _save_message(session_id, role="user", content=message)

    result = answer_question(message, history=history)

    _save_message(session_id, role="assistant", content=result.reply)

    return ChatResponse(
        session_id=session_id,
        reply=result.reply,
        sources=result.sources,
        is_handoff=result.is_handoff,
    )


def list_sessions() -> list[ChatSessionSummary]:
    """Returns all chat sessions, most recently updated first, for the sidebar list."""
    return sorted(
        [
            ChatSessionSummary(
                session_id=sid,
                title=data["title"],
                created_at=data["created_at"],
                updated_at=data["updated_at"],
            )
            for sid, data in _sessions.items()
        ],
        key=lambda s: s.updated_at,
        reverse=True,
    )


def get_session(session_id: str) -> ChatSessionDetail | None:
    """Returns full detail (every message) for one session, or None if it doesn't exist."""
    session = _sessions.get(session_id)
    if session is None:
        return None
    return ChatSessionDetail(
        session_id=session_id,
        title=session["title"],
        created_at=session["created_at"],
        messages=session["messages"],
    )