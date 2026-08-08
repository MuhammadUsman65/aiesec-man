"""
Splits raw document text into smaller, overlapping chunks.

Why we chunk at all: LLMs and embedding models work best with focused,
bite sized pieces of text rather than one giant document. If we embedded
an entire multi page document as a single vector, that vector would
represent a blurry average of everything in it, and retrieval would be
far less accurate. Small chunks mean each vector represents one specific
idea, so when a user asks a specific question, we can find the specific
chunk that actually answers it.

Why overlap: if chunks were cut with zero overlap, an important sentence
could land right on a boundary and get split in half, losing meaning in
both halves. A small overlap, a sentence or two repeated between
consecutive chunks, makes sure ideas near a boundary stay intact in at
least one chunk.
"""


def chunk_text(
    text: str,
    chunk_size: int = 800,
    chunk_overlap: int = 100,
) -> list[str]:
    """
    Splits `text` into a list of overlapping chunks.

    chunk_size: target number of characters per chunk.
    chunk_overlap: how many characters from the end of one chunk are
                   repeated at the start of the next.

    This is a simple character based splitter. It can still cut a word
    in half sometimes, but it's predictable, fast, and good enough to
    start with. We can upgrade to a smarter, sentence aware splitter
    later if retrieval quality needs it.
    """
    if chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap must be smaller than chunk_size")

    # Collapse extra whitespace so chunk boundaries aren't wasted on blank lines
    text = " ".join(text.split())

    if len(text) <= chunk_size:
        return [text] if text else []

    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])

        # Move the window forward, but step back by chunk_overlap so the
        # next chunk repeats a bit of the previous one
        start = end - chunk_overlap

    return chunks