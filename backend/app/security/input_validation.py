"""
Basic checks and cleanup applied to every incoming user message before
it goes anywhere near retrieval or the LLM.
"""

MAX_MESSAGE_LENGTH = 2000  # matches the limit already set on ChatRequest in Phase 2, this is a second layer of the same rule


class InputValidationError(Exception):
    """Raised when a message fails validation and should be rejected outright."""
    pass


def clean_and_validate(message: str) -> str:
    """
    Strips control characters that have no reason to be in a normal
    chat message (and can sometimes be used to confuse parsers or
    downstream systems), then checks basic constraints.
    Raises InputValidationError if the message should be rejected
    entirely.
    """
    cleaned = "".join(
        ch for ch in message if ch in ("\n", "\t") or ord(ch) >= 32
    )
    cleaned = cleaned.strip()

    if not cleaned:
        raise InputValidationError("Message is empty after cleaning.")

    if len(cleaned) > MAX_MESSAGE_LENGTH:
        raise InputValidationError(f"Message exceeds {MAX_MESSAGE_LENGTH} characters.")

    return cleaned