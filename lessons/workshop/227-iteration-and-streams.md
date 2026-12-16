# Iteration and streams

[Workshop catalog](README.md) · [Fundamentals](README.md#fundamentals)

Predict each result before running it. Change one input and explain which rule still holds.

## 227 Stop at the first invalid sample

Keep a valid prefix. Run `python -m lessons.workshop 227`.

    >>> from itertools import takewhile
    >>> def solve(x):
    ...     return list(takewhile(lambda n: n >= 0, x))
    >>> solve([1, 0, -1, 2])
    [1, 0]
    >>> solve([-1, 2])
    []

The iterator consumes the failing item and ignores later valid readings. Filtering would cross the boundary.

## 228 Skip a header prefix

Discard only leading comments. Run `python -m lessons.workshop 228`.

    >>> from itertools import dropwhile
    >>> def solve(x):
    ...     return list(dropwhile(lambda s: s.startswith('#'), x))
    >>> solve(['#h', 'v', '#x'])
    ['v', '#x']
    >>> solve(['#h'])
    []

Once the first record arrives the predicate stops running. Embedded comments need another policy.

## 229 Bound an infinite source

Take a finite sample from an arithmetic progression. Run `python -m lessons.workshop 229`.

    >>> from itertools import count, islice
    >>> def solve(x):
    ...     return list(islice(count(3, 2), x))
    >>> solve(3)
    [3, 5, 7]
    >>> solve(0)
    []

The generator uses constant state. The list grows with the requested limit.

## 230 Expose unequal stream lengths

Pair records without dropping a trailing item. Run `python -m lessons.workshop 230`.

    >>> from itertools import zip_longest
    >>> def solve(x):
    ...     return list(zip_longest('ab', x))
    >>> solve('xy')
    [('a', 'x'), ('b', 'y')]
    >>> solve('x')
    [('a', 'x'), ('b', None)]

Padding reveals missing data. Select a distinct sentinel if null is valid.

## 231 Flatten one level

Join batches in sequence. Run `python -m lessons.workshop 231`.

    >>> from itertools import chain
    >>> def solve(x):
    ...     return list(chain.from_iterable(x))
    >>> solve([[1], [], [2, 3]])
    [1, 2, 3]
    >>> solve([[[1]]])
    [[1]]

Lazy chaining avoids repeated list concatenation. Deeper nesting remains intact.
