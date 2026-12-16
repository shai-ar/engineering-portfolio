# Algorithm costs

[Workshop catalog](README.md) · [Fundamentals](README.md#fundamentals)

Predict each result before running it. Change one input and explain which rule still holds.

## 247 Count pair comparisons

Compare every item only with later items. Run `python -m lessons.workshop 247`.

    >>> def solve(x):
    ...     return x * (x - 1) // 2
    >>> solve(5)
    10
    >>> solve(1)
    0

The triangular count grows quadratically. It assumes no early exit.

## 248 Bound binary search probes

Halve a sorted search interval until empty. Run `python -m lessons.workshop 248`.

    >>> def solve(x):
    ...     return x.bit_length()
    >>> solve(8)
    4
    >>> solve(0)
    0

A power of two needs one final probe in the worst case. The bound assumes constant-time indexing.

## 249 Estimate doubling copies

Grow an array from capacity one by doubling when full. Run `python -m lessons.workshop 249`.

    >>> def solve(x):
    ...     return sum(1 << i for i in range((x - 1).bit_length()))
    >>> solve(5)
    7
    >>> solve(4)
    3

Copies form a geometric series. The model excludes allocation overhead and assumes positive size.

## 250 Measure short-circuit work

Count how many Boolean values all consumes. Run `python -m lessons.workshop 250`.

    >>> def solve(x):
    ...     it = iter(x)
    ...     result = all(it)
    ...     return len(x) - len(list(it))
    >>> solve([True, False, True])
    2
    >>> solve([True, True, True])
    3

The first false value stops evaluation. Measuring the remainder here adds a second traversal.

## 251 Size a dense adjacency table

Reserve one cell per ordered vertex pair including self-links. Run `python -m lessons.workshop 251`.

    >>> def solve(x):
    ...     return x ** 2
    >>> solve(10)
    100
    >>> solve(0)
    0

Doubling vertices quadruples storage. Sparse adjacency lists save space when few edges exist.
