# Evaluation and release decisions

[Software essentials for AI systems](README.md#software-essentials-for-ai-systems) · [Model contracts](252-model-contracts.md)

A team wants to replace its ticket router. A single average can hide missing predictions, unsafe automation or a regression in a small queue. These fixtures isolate one decision at a time.

## 260 Compare predictions by case ID

Run `python -m lessons.workshop 260`. An asynchronous worker returns predictions out of order. Require exactly one result per evaluation case before scoring.

    >>> def correct(labels, results):
    ...     indexed = {}
    ...     for case, guess in results:
    ...         if case in indexed:
    ...             raise ValueError("duplicate prediction")
    ...         indexed[case] = guess
    ...     if indexed.keys() != labels.keys():
    ...         raise ValueError("case mismatch")
    ...     return sum(indexed[k] == labels[k] for k in labels)
    >>> labels = {1: "billing", 2: "support"}
    >>> correct(labels, [(2, "support"), (1, "billing")])
    2
    >>> correct(labels, [(1, "billing")])
    Traceback (most recent call last):
    ...
    ValueError: case mismatch
    >>> correct(labels, [(1, "billing"), (1, "billing")])
    Traceback (most recent call last):
    ...
    ValueError: duplicate prediction

Indexing costs one entry per case. Scoring only the intersection would hide missing predictions. This fixture assumes unique reference IDs. Try replacing case 2 with an unknown ID while keeping the result count constant.

## 261 Measure the cost of abstention

Run `python -m lessons.workshop 261`. Low-confidence predictions go to a reviewer. Measure the automated share of traffic and the error rate within that share.

    >>> def selective(rows, threshold):
    ...     accepted = [ok for score, ok in rows if score >= threshold]
    ...     coverage = len(accepted) / len(rows) if rows else None
    ...     risk = accepted.count(False) / len(accepted) if accepted else None
    ...     return coverage, risk
    >>> rows = [(0.9, True), (0.8, False), (0.6, True), (0.5, False)]
    >>> selective(rows, 0.8)
    (0.5, 0.5)
    >>> selective(rows, 0.9)
    (0.25, 0.0)
    >>> selective(rows, 1.0)
    (0.0, None)

Raising the threshold sends more work to reviewers. With no automated decisions, error rate is undefined. Estimate the review queue for 100 similar requests. Four observations cannot establish a deployment threshold.

## 262 Detect a hidden queue regression

Run `python -m lessons.workshop 262`. Compare old and new correct counts on the same fixed cases. Predict whether the aggregate and the smallest queue move together.

    >>> def compare(groups):
    ...     delta = {name: after - before for name, (before, after) in groups.items()}
    ...     return sum(delta.values()), sorted(name for name, d in delta.items() if d < 0)
    >>> compare({"general": (80, 85), "refunds": (9, 6)})
    (2, ['refunds'])
    >>> compare({"general": (80, 82), "refunds": (9, 9)})
    (2, [])

Both candidates add two correct predictions overall. Only the first loses three refund cases. This comparison assumes disjoint groups with fixed denominators. Try weighting refund errors twice as heavily and recompute the net benefit.

## 263 Quantify uncertainty after zero errors

Run `python -m lessons.workshop 263`. Zero observed mistakes do not guarantee zero risk. For independent trials with constant error probability p, the chance of no errors in n trials is (1 − p) raised to n. Solve for p at a 5% tail probability.

    >>> from math import expm1, log
    >>> def upper_bound(n):
    ...     if type(n) is not int or n <= 0:
    ...         raise ValueError("positive trial count required")
    ...     return -expm1(log(0.05) / n)
    >>> round(upper_bound(10), 3), round(upper_bound(100), 3)
    (0.259, 0.03)
    >>> upper_bound(100) < 0.01, upper_bound(300) < 0.01
    (False, True)
    >>> upper_bound(0)
    Traceback (most recent call last):
    ...
    ValueError: positive trial count required

This one-sided 95% upper confidence bound applies only to zero failures. Repeating the same ticket does not supply independent evidence. Find the smallest sample size that brings the bound below 1% and explain how a shift in incoming traffic could invalidate the estimate.
