"""Run one synthetic lesson by name or run every example with all."""
import argparse
import json
from math import hypot

from .retrieval import search, tokens
from .retrieval_benchmark import DOCUMENTS, QUERIES, benchmark
from .retrieval_eval import evaluate
from .retrieval_primitives import chunks, fuse


def corpus(tenant, documents=DOCUMENTS):
    if not isinstance(tenant, str) or not tenant.strip():
        raise ValueError("invalid tenant")
    items = {}
    for owner, key, text in documents:
        if owner != tenant:
            continue
        if key in items:
            raise ValueError("duplicate document in tenant")
        items[key] = text
    return items


def lexical(query, tenant="a", k=3):
    return [key for key, _ in search(DOCUMENTS, tenant, query, k)]


def postings(tenant, documents=DOCUMENTS):
    index = {}
    for key, text in corpus(tenant, documents).items():
        for term in sorted(set(tokens(text))):
            index.setdefault(term, []).append(key)
    return index


LESSONS = {
    "normalize": lambda: tokens(QUERIES[0][1].upper() + "!"),
    "windows": lambda: chunks(corpus("a")["retry"], 3, 2),
    "postings": lambda: postings("a"),
    "bm25": lambda: lexical(QUERIES[1][1]),
}


# Hand-built topic axes shared by the item and query encoders.
TOPICS = ({"ledger", "transfer", "balance", "payment"},
          {"retry", "circuit", "breaker", "recovery", "outage"},
          {"trace", "span", "telemetry", "monitoring"})


def encode(text):
    terms = set(tokens(text))
    counts = [len(topic & terms) for topic in TOPICS]
    norm = hypot(*counts) or 1
    return tuple(value / norm for value in counts)


def bucket(vector):
    return max(range(len(vector)), key=vector.__getitem__)


def nearest(query, tenant="a", approximate=False):
    items = {key: encode(text) for key, text in corpus(tenant).items()}
    vector = encode(query)
    scores = {}
    for key, item in items.items():
        if approximate and bucket(item) != bucket(vector):
            continue
        score = sum(a * b for a, b in zip(vector, item, strict=True))
        if score > 0:
            scores[key] = score
    return sorted(scores, key=lambda key: (-scores[key], key))


def ann_recall():
    query = "payment outage"
    exact = nearest(query)
    candidates = nearest(query, approximate=True)
    return {"exact": exact, "candidates": candidates,
            "recall": evaluate(candidates, exact)["recall"]}


def personalized(history, tenant="a"):
    items = corpus(tenant)
    if (not isinstance(history, (tuple, list)) or len(history) > 100
            or any(not isinstance(key, str) for key in history)):
        raise ValueError("history must contain up to 100 document IDs")
    profile = " ".join(items[key] for key in history if key in items)
    return nearest(profile, tenant)


LESSONS.update({
    "representation": lambda: encode("payment outage"),
    "exact": lambda: nearest("payment"),
    "ann": ann_recall,
    "towers": lambda: personalized(["retry", "trace"]),
})


def hybrid(query, tenant="a"):
    return fuse([lexical(query, tenant), nearest(query, tenant)])


def rerank(query, tenant="a"):
    items = corpus(tenant)
    return promote(query, hybrid(query, tenant), items)


def promote(query, candidates, items):
    # A stable sort preserves fusion order within each phrase-match group.
    return sorted(candidates, key=lambda key: query.casefold() not in items[key].casefold())


def expand(query, tenant="a"):
    aliases = {"payment": "transfer", "outage": "recovery"}
    return lexical(" ".join(aliases.get(term, term) for term in tokens(query)), tenant)


def diversify(query, tenant="a"):
    items = corpus(tenant)
    windows = [(tenant, (key, i), window) for key, text in items.items()
               for i, window in enumerate(chunks(text, 3, 2))]
    ranked = [key for (key, _), _score in search(windows, tenant, query)]
    return {"windows": ranked, "parents": list(dict.fromkeys(ranked))}


LESSONS.update({
    "expansion": lambda: expand("outage"),
    "fusion": lambda: hybrid("trace payment"),
    "rerank": lambda: rerank("circuit breaker"),
    "diversity": lambda: diversify("circuit trace"),
})


def serve(tenant, query, k=3):
    """Caller supplies authenticated scope. Only fixture tenants exist here."""
    if not isinstance(tenant, str) or tenant not in {"a", "b"}:
        raise ValueError("unknown tenant")
    if type(k) is not int or not 1 <= k <= 3:
        raise ValueError("invalid serving limit")
    if not isinstance(query, str) or not query.strip() or len(query) > 256:
        raise ValueError("invalid query")
    return hybrid(query, tenant)[:k]


def rank_loss():
    truth = {"ledger"}
    return [evaluate(order, truth) for order in
            (["ledger", "trace"], ["trace", "ledger"])]


LESSONS.update({
    "metrics": rank_loss,
    "benchmark": benchmark,
    "isolation": lambda: {tenant: serve(tenant, "payment") for tenant in ("a", "b")},
    "serving": lambda: serve("a", "trace payment", 1),
})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lesson", choices=[*LESSONS, "all"])
    name = parser.parse_args().lesson
    selected = LESSONS if name == "all" else {name: LESSONS[name]}
    print(json.dumps({key: lesson() for key, lesson in selected.items()},
                     sort_keys=True, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
