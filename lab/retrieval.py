"""Tenant-scoped lexical BM25 baseline; not an LLM or authentication layer."""
import re
import unicodedata
from collections import Counter
from math import log1p

def tokens(text):
    if not isinstance(text, str):
        raise ValueError("text must be a string")
    text = unicodedata.normalize("NFC", text)
    return re.findall(r"\w+", text.casefold())

def search(documents, tenant, query, k=5):
    """Documents are (tenant_id, document_id, text); caller authenticates tenant."""
    if (not isinstance(tenant, str) or not tenant.strip() or type(k) is not int
            or not 1 <= k <= 100 or not isinstance(query, str) or len(query) > 4096):
        raise ValueError("invalid query")
    # Validate identities before scoring or truncation. Evaluation and fusion
    # both require each document to occupy at most one position.
    corpus = []
    seen = set()
    for owner, document_id, text in documents:
        if owner != tenant:
            continue
        if document_id in seen:
            raise ValueError("duplicate document in tenant")
        seen.add(document_id)
        corpus.append((document_id, Counter(tokens(text))))
    if not corpus:
        return []
    avg = sum(sum(c.values()) for _,c in corpus) / len(corpus) or 1
    terms = sorted(set(tokens(query)))
    df = {t:sum(t in c for _,c in corpus) for t in terms}
    scores = []
    for i,c in corpus:
        length = sum(c.values())
        score = 0.0
        for t in terms:
            f = c[t]
            if f:
                idf = log1p((len(corpus)-df[t]+0.5)/(df[t]+0.5))
                score += idf * f * 2.2 / (f + 1.2*(0.25+0.75*length/avg))
        if score:
            scores.append((i,score))
    return sorted(scores,key=lambda x:(-x[1],x[0]))[:k]
