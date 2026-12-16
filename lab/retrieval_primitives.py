"""Independent retrieval primitives for synthetic offline experiments."""

MAX_INPUT_CHARS = 100_000
MAX_OUTPUT_CHARS = 1_000_000


def chunks(text, size=32, overlap=8):
    """Split whitespace tokens into bounded overlapping windows."""
    if type(size) is not int or type(overlap) is not int or not 0 <= overlap < size <= 1024:
        raise ValueError("invalid window")
    if not isinstance(text, str) or len(text) > MAX_INPUT_CHARS:
        raise ValueError("invalid input or character budget exceeded")
    words = text.split(None, 10000)
    if len(words) > 10000:
        raise ValueError("document exceeds token budget")
    # Prefix lengths include a trailing separator per word. Account for
    # every repeated character before materializing any overlapping output.
    lengths = [0]
    for word in words:
        lengths.append(lengths[-1] + len(word) + 1)
    starts = []
    remaining = MAX_OUTPUT_CHARS
    for start in range(0, len(words), size - overlap):
        end = min(start + size, len(words))
        remaining -= lengths[end] - lengths[start] - 1
        if remaining < 0:
            raise ValueError("window output budget exceeded")
        starts.append(start)
        if start + size >= len(words):
            break
    return [" ".join(words[start:start + size]) for start in starts]


def fuse(rankings, constant=60):
    """Reciprocal rank fusion with deterministic document-ID tie breaks."""
    if type(constant) is not int or not 1 <= constant <= 1000:
        raise ValueError("invalid rank constant")
    scores = {}
    for index, ranking in enumerate(rankings):
        if index >= 16:
            raise ValueError("too many rankings")
        seen = set()
        for rank, doc in enumerate(ranking, 1):
            if rank > 100 or not isinstance(doc, str) or not doc or doc in seen:
                raise ValueError("invalid ranked document")
            seen.add(doc)
            scores[doc] = scores.get(doc, 0.0) + 1 / (constant + rank)
    return sorted(scores, key=lambda doc: (-scores[doc], doc))
