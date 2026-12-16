"""Run one synthetic lesson by name or run every example with all."""
import argparse
import json
from math import hypot

from .retrieval import search, tokens
from .retrieval_benchmark import DOCUMENTS, QUERIES, benchmark
from .retrieval_eval import evaluate
from .retrieval_primitives import chunks, fuse


def corpus(tenant):
    return {key: text for owner, key, text in DOCUMENTS if owner == tenant}


def lexical(query, tenant="a", k=3):
    return [key for key, _ in search(DOCUMENTS, tenant, query, k)]


def postings(tenant):
    index = {}
    for key, text in corpus(tenant).items():
        for term in sorted(set(tokens(text))):
            index.setdefault(term, []).append(key)
    return index


LESSONS = {
    "normalize": lambda: tokens(QUERIES[0][1].upper() + "!"),
    "windows": lambda: chunks(corpus("a")["retry"], 3, 2),
    "postings": lambda: postings("a"),
    "bm25": lambda: lexical(QUERIES[1][1]),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lesson", choices=[*LESSONS, "all"])
    name = parser.parse_args().lesson
    selected = LESSONS if name == "all" else {name: LESSONS[name]}
    print(json.dumps({key: lesson() for key, lesson in selected.items()},
                     sort_keys=True, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
