# Sequence boundaries

[Workshop catalog](README.md) · [Fundamentals](README.md#fundamentals)

Predict each result before running it. Change one input and explain which rule still holds.

## 207 Clip a half-open slice

Read from index one up to an exclusive stop. Run `python -m lessons.workshop 207`.

    >>> def solve(x):
    ...     return 'abcd'[1:x]
    >>> solve(3)
    'bc'
    >>> solve(1)
    ''

Equal endpoints select nothing. Slices copy the selected text and tolerate oversized bounds.

## 208 Find overlapping pairs

Build edges between adjacent symbols. Run `python -m lessons.workshop 208`.

    >>> from itertools import pairwise
    >>> def solve(x):
    ...     return list(pairwise(x))
    >>> solve('aba')
    [('a', 'b'), ('b', 'a')]
    >>> solve('a')
    []

The iterator retains one prior item. Materializing all pairs costs linear space.

## 209 Rotate a sequence

Move the first two items to the end. Run `python -m lessons.workshop 209`.

    >>> def solve(x):
    ...     return x[2:] + x[:2]
    >>> solve('abcd')
    'cdab'
    >>> solve('ab')
    'ab'

Slicing copies data. For arbitrary distances on shorter sequences reduce the distance modulo the nonzero length.

## 210 Check a palindrome

Test symmetry by reversal. Run `python -m lessons.workshop 210`.

    >>> def solve(x):
    ...     return x == x[::-1]
    >>> solve('level')
    True
    >>> solve('levels')
    False

A reversed copy uses linear space. A two-pointer scan can stop at the first mismatch.

## 211 Locate a missing delimiter

Find the first separator. Run `python -m lessons.workshop 211`.

    >>> def solve(x):
    ...     return x.find(':')
    >>> solve('a:b')
    1
    >>> solve('ab')
    -1

The absence sentinel is also a valid negative index. Check it before slicing.
