"""Offline binary relevance metrics for a single ranked query."""
from math import log2
from itertools import islice


def evaluate(ranked_ids, relevant_ids, k=5):
    """Return recall, reciprocal rank and nDCG at k; empty truth scores zero."""
    if type(k) is not int or not 1 <= k <= 100:
        raise ValueError('k must be an integer in [1, 100]')
    ranked = list(islice(ranked_ids, k))
    if len(set(ranked)) != len(ranked):
        raise ValueError('duplicate ranked document IDs')
    relevant = set(relevant_ids)
    hits = [i for i, doc in enumerate(ranked, 1) if doc in relevant]
    ideal = sum(1 / log2(i + 1) for i in range(1, min(k, len(relevant)) + 1))
    return {
        'recall': len(hits) / len(relevant) if relevant else 0.0,
        'mrr': 1 / hits[0] if hits else 0.0,
        'ndcg': sum(1 / log2(i + 1) for i in hits) / ideal if ideal else 0.0,
    }
