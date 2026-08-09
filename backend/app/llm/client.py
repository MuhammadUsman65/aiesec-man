"""
Thin wrapper around the Groq API. This is the only file in the app that
directly talks to the LLM provider. Keeping it isolated here means if
you ever want to switch providers, or switch models, only this file
changes, nothing else in the app needs to know or care.
"""

from groq import Groq, GroqError

from app.core.config import settings

_client = Groq(api_key=settings.groq_api_key)


class LLMError(Exception):
    """
    Our own error type for anything that goes wrong talking to the LLM.
    We catch Groq's own exceptions (rate limits, timeouts, auth issues,
    the API being down, several different classes) and re-raise them as
    this one type instead. That way the rest of the app only ever needs
    to handle one error type, not memorize every exception Groq's SDK
    might throw. It also gives us one clear place to later decide: any
    LLM failure should fall back to the handoff message, not crash the
    whole request.
    """
    pass


def generate_reply(system_prompt: str, conversation: list[dict]) -> str:
    """
    Sends a system prompt plus conversation history to Groq and returns
    the model's reply as plain text.

    conversation is a list of {"role": "user"/"assistant", "content": str}
    dicts, oldest message first, same shape as the ChatMessage schema
    from Phase 2.
    """
    messages = [{"role": "system", "content": system_prompt}] + conversation

    try:
        response = _client.chat.completions.create(
            model=settings.groq_model,
            messages=messages,
            temperature=0.2,  # low temperature: we want grounded, consistent answers, not creative or random ones
            max_tokens=1024,
        )
    except GroqError as e:
        raise LLMError(f"Groq API call failed: {e}") from e

    return response.choices[0].message.content