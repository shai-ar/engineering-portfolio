# Ordering and selection

[Workshop catalog](README.md) · [Fundamentals](README.md#fundamentals)

Predict each result before running it. Change one input and explain which rule still holds.

## 222 Preserve tied arrival order

Sort by length while retaining the arrival order of ties. Run `python -m lessons.workshop 222`.

    >>> def solve(x):
    ...     return sorted(x, key=len)
    >>> solve(['zz', 'b', 'a'])
    ['b', 'a', 'zz']
    >>> solve(['b', 'a'])
    ['b', 'a']

Stable sorting makes prior order meaningful. Unordered inputs lose that guarantee.

## 223 Order numeric text

Compare numeric labels by parsed value. Run `python -m lessons.workshop 223`.

    >>> def solve(x):
    ...     return sorted(x, key=int)
    >>> solve(['10', '2'])
    ['2', '10']
    >>> solve(['02', '2'])
    ['02', '2']

Equal keys keep their spelling. Parsing assumes valid integer text.

## 224 Check strict monotonicity

Test adjacent values for strict order. Run `python -m lessons.workshop 224`.

    >>> from itertools import pairwise
    >>> def solve(x):
    ...     return all(a < b for a, b in pairwise(x))
    >>> solve([1, 3, 8])
    True
    >>> solve([1, 3, 3])
    False

Transitivity makes local checks sufficient. Empty sequences pass by convention.

## 225 Break a score tie

Select the highest score then the smallest name. Run `python -m lessons.workshop 225`.

    >>> def solve(x):
    ...     return min(x, key=lambda p: (-p[1], p[0]))
    >>> solve([('b', 4), ('a', 4)])
    ('a', 4)
    >>> solve([('a', 3), ('b', 4)])
    ('b', 4)

One scan avoids sorting. Negation assumes numeric scores.

## 226 Find a second distinct score

Rank unique values. Run `python -m lessons.workshop 226`.

    >>> def solve(x):
    ...     return next(iter(sorted(set(x), reverse=True)[1:]), None)
    >>> solve([9, 9, 4])
    4
    >>> solve([9, 9]) is None
    True

A set removes ties before sorting. Tracking only two maxima can reduce memory on large inputs.
