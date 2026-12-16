# References and mutation

[Workshop catalog](README.md) · [Fundamentals](README.md#fundamentals)

Predict each result before running it. Change one input and explain which rule still holds.

## 212 Trace shared rows

Compare row identities before writing a grid. Run `python -m lessons.workshop 212`.

    >>> def solve(x):
    ...     return x[0] is x[1]
    >>> solve([[0]] * 2)
    True
    >>> solve([[0] for _ in range(2)])
    False

Repetition reuses one reference. Independent allocation costs one list per row.

## 213 Freeze a snapshot

Use an ordered immutable key for a path. Run `python -m lessons.workshop 213`.

    >>> def solve(x):
    ...     return tuple(x) == (1, 2)
    >>> solve([1, 2])
    True
    >>> solve([2, 1])
    False

Copying preserves order and costs linear space. Nested mutable objects remain shared.

## 214 Distinguish shallow copies

Inspect ownership after copying an outer list. Run `python -m lessons.workshop 214`.

    >>> from copy import copy, deepcopy
    >>> def solve(x):
    ...     original = [[1]]
    ...     clone = x(original)
    ...     return clone[0] is original[0]
    >>> solve(copy)
    True
    >>> solve(deepcopy)
    False

A shallow copy still shares the inner list. Deep copying isolates nested edits at extra cost.

## 215 Separate missing from null

Read an optional property. Run `python -m lessons.workshop 215`.

    >>> def solve(x):
    ...     return x.get('k', 'absent')
    >>> solve({'k': None}) is None
    True
    >>> solve({})
    'absent'

The fallback applies only to a missing key. Use a unique sentinel when the fallback string could be data.

## 216 Track a consumed iterator

Read a source twice. Run `python -m lessons.workshop 216`.

    >>> def solve(x):
    ...     return list(x), list(x)
    >>> solve(iter([1, 2]))
    ([1, 2], [])
    >>> solve([1, 2])
    ([1, 2], [1, 2])

Iterators carry a cursor while lists create new iterators. Buffering restores replay at a memory cost.
