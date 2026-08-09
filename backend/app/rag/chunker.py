"""
Splits raw document text into smaller, overlapping chunks, only ever
cutting between words, never in the middle of one.

Why we chunk at all: LLMs and embedding models work best with focused,
bite sized pieces of text rather than one giant document. Small chunks
mean each vector represents one specific idea, so when a user asks a
specific question, we can find the specific chunk that actually
answers it.

Why word boundaries matter: an earlier version of this function split
by raw character count, which occasionally cut a word in half (e.g.
"shall" becoming just "s"). That's not just messy to read, it actively
damages answer quality, a clause number or key word getting sliced
mid-word means the LLM is working with corrupted information. This
version walks word by word instead, so a cut only ever happens at a
space.

Why overlap: if chunks had zero overlap, an idea sitting right at a
boundary could end up split across two chunks with neither one
containing the full thought. A small overlap, a handful of words
repeated at the start of the next chunk, keeps ideas near a boundary
intact in at least one chunk.
"""


def chunk_text(
    text: str,
    chunk_size: int = 800,
    chunk_overlap: int = 100,
) -> list[str]:
    """
    Splits `text` into a list of overlapping chunks.

    chunk_size: target number of characters per chunk (actual chunks
                may land slightly under this, since we stop adding
                words once the next one would push past the limit).
    chunk_overlap: roughly how many characters from the end of one
                   chunk get repeated at the start of the next,
                   measured in whole words, never a partial one.
    """
    text = " ".join(text.split())  # collapse extra whitespace first
    if not text:
        return []

    if len(text) <= chunk_size:
        return [text]

    words = text.split(" ")
    chunks = []
    current_words = []
    current_len = 0

    for word in words:
        # +1 accounts for the space that will sit between this word
        # and the one before it
        added_len = len(word) + (1 if current_words else 0)

        if current_len + added_len > chunk_size and current_words:
            chunks.append(" ".join(current_words))

            # Build the overlap: carry the last few whole words from
            # this chunk forward, so the next chunk doesn't start from
            # a completely blank slate.
            overlap_words = []
            overlap_len = 0
            for w in reversed(current_words):
                overlap_len += len(w) + 1
                if overlap_len > chunk_overlap:
                    break
                overlap_words.insert(0, w)

            current_words = overlap_words
            current_len = sum(len(w) + 1 for w in current_words)

        current_words.append(word)
        current_len += added_len

    if current_words:
        chunks.append(" ".join(current_words))

    return chunks