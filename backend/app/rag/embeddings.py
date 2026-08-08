"""
Turns text into vectors (embeddings) using a small local model.

We use fastembed instead of the more common sentence-transformers
library. sentence-transformers pulls in PyTorch, a large, heavy
dependency, often 500MB or more, plus real RAM usage at runtime.
Since this app is going to be hosted for free, where memory is usually
capped around 512MB to 1GB, that's a real risk of crashing on startup
or running too slowly. fastembed uses ONNX Runtime instead, doing the
same job with a much smaller footprint.

Model used: BAAI/bge-small-en-v1.5, producing 384-dimensional vectors.
Good balance of quality and size for a project this size.
"""

from fastembed import TextEmbedding

# Loaded once when this module is first imported, not on every request.
# Loading a model is relatively slow (reads weight files off disk), so
# we want exactly one shared instance for the whole app's lifetime.
_model = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")


def embed_texts(texts: list[str]) -> list[list[float]]:
    """
    Turns a list of text strings into a list of embedding vectors,
    one vector per input string, in the same order.
    fastembed returns numpy arrays internally, we convert to plain
    Python lists so they're easy to store in Chroma and to serialize
    to JSON later if needed.
    """
    embeddings = _model.embed(texts)
    return [vector.tolist() for vector in embeddings]