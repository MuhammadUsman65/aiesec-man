"""
The core RAG logic: given a user's question, run it through several
safety checkpoints, and either generate a grounded, cited answer or
fall back to the handoff message. This is where every guardrail in
the app converges.
"""

from app.rag.retriever import retrieve, format_context
from app.llm.client import generate_reply, LLMError
from app.schemas.chat import SourceChunk
from app.security.input_validation import clean_and_validate, InputValidationError
from app.security.prompt_injection import contains_injection_attempt
from app.security.output_validation import is_confident_answer

HANDOFF_MESSAGE = (
    "Sorry unfortunately i can not help you with this. Please feel free "
    "to contact your Regional Leadership body to get your query addressed. "
    "thank you."
)

SYSTEM_PROMPT_TEMPLATE = """You are an assistant that answers questions using ONLY the information provided in the context below. This context comes from official AIESEC documents.

Rules you must follow:
1. Only use information found in the context below to answer. Do not use outside knowledge, even if you know the answer from elsewhere.
2. You may combine multiple facts that are explicitly stated in the context to form one complete answer, even if no single sentence states the full answer on its own. For example, if the context says a specific office conducts the appraisals that identify a need for some action, you may describe that office as the one responsible for that action.
3. However, never introduce a fact, name, number, role, or conclusion that is not clearly supported by what is explicitly in the context. Combining stated facts is allowed, inventing new ones is not.
4. If the context genuinely does not contain enough information to answer, even after combining what's there, say so plainly instead of guessing.
5. Keep answers clear and to the point.
6. When the context includes clause, section, or chapter numbers (for example "6.1.1.2" or "Chapter 6"), cite them alongside your answer so the user can look up the exact source, formatted like: (Clause 6.1.1.2) or (Chapter 6, Clause 6.1.1.2). Only cite a number if it is literally present in the context below. Never invent, guess, or reconstruct a clause number that isn't explicitly there.

Context:
{context}
"""


class RAGResult:
    """
    Plain container for the result of answering one question.
    Kept separate from the ChatResponse schema (Phase 2), this service
    doesn't know about chat sessions, that's chat_service's job. This
    just holds reply, sources, and is_handoff.
    """
    def __init__(self, reply: str, sources: list[SourceChunk], is_handoff: bool):
        self.reply = reply
        self.sources = sources
        self.is_handoff = is_handoff


def _handoff() -> RAGResult:
    """Small helper so every guardrail checkpoint returns the exact same shape."""
    return RAGResult(reply=HANDOFF_MESSAGE, sources=[], is_handoff=True)


def answer_question(question: str, history: list[dict] | None = None) -> RAGResult:
    """
    Full RAG pipeline with guardrails, in order:

    1. Input validation, reject junk or malformed messages.
    2. Prompt injection check, reject manipulation attempts before they
       ever reach the LLM.
    3. Retrieval confidence, if nothing relevant was found, hand off
       immediately without spending an LLM call.
    4. LLM call, generate the answer (with recent conversation history
       for context on follow-up questions), catching any provider failure.
    5. Output confidence, if the LLM itself hedged, hand off instead of
       showing users its raw uncertainty.

    Any single checkpoint failing means the same graceful handoff, the
    user never sees which specific layer caught the problem.
    """
    try:
        question = clean_and_validate(question)
    except InputValidationError:
        return _handoff()

    if contains_injection_attempt(question):
        return _handoff()

    chunks = retrieve(question)
    if not chunks:
        return _handoff()

    context = format_context(chunks)
    system_prompt = SYSTEM_PROMPT_TEMPLATE.format(context=context)

    conversation = (history or []) + [{"role": "user", "content": question}]

    try:
        reply = generate_reply(
            system_prompt=system_prompt,
            conversation=conversation,
        )
    except LLMError:
        return _handoff()

    if not is_confident_answer(reply):
        return _handoff()

    sources = [
        SourceChunk(
            document_name=chunk["document_name"],
            chunk_text=chunk["chunk_text"],
            score=chunk["score"],
        )
        for chunk in chunks
    ]

    return RAGResult(reply=reply, sources=sources, is_handoff=False)