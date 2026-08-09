"""
Checks the LLM's reply after it's generated, and decides whether it's
confident enough to send to the user as-is, or whether it should be
replaced with the standard handoff message instead.

Why this is needed even though rag_service.py already checks retrieval
confidence: that earlier check only tells us "some related text
exists". It doesn't guarantee the LLM actually managed to answer
confidently from it. The LLM was instructed to say so plainly if the
context wasn't enough (see rag_service.py's system prompt), this file
catches that admission and converts it into your standard, consistent
handoff message instead of showing users the model's own varied
hedging phrases every time.
"""

UNCERTAIN_PHRASES = [
    "i don't have enough information",
    "i do not have enough information",
    "the context does not contain",
    "the provided context does not",
    "i cannot answer",
    "i can't answer",
    "not mentioned in the context",
    "no information about this",
    "i don't know",
    "i do not know",
]


def is_confident_answer(reply: str) -> bool:
    """Returns False if the reply looks hedged, True otherwise."""
    lowered = reply.lower()
    return not any(phrase in lowered for phrase in UNCERTAIN_PHRASES)