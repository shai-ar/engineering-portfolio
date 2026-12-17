# Counting and indexing

[Workshop catalog](README.md) · [Fundamentals](README.md#fundamentals)

Predict each result before running it. Change one input and explain which rule still holds.

## 217 Compare anagram inventories

Compare character multiplicities. Run `python -m lessons.workshop 217`.

    >>> from collections import Counter
    >>> def solve(x):
    ...     return Counter(x) == Counter('abb')
    >>> solve('bab')
    True
    >>> solve('ab')
    False

A set loses repeated characters. Counts use one entry per distinct symbol.

## 218 Keep first occurrences

Deduplicate while preserving encounter order. Run `python -m lessons.workshop 218`.

    >>> def solve(x):
    ...     return list(dict.fromkeys(x))
    >>> solve([3, 1, 3])
    [3, 1]
    >>> solve([])
    []

Dictionary insertion order avoids sorting but requires hashable keys.

## 219 Invert a mapping safely

Decide whether each value can identify one original key. Run `python -m lessons.workshop 219`.

    >>> def solve(x):
    ...     return len(set(x.values())) == len(x)
    >>> solve({'a': 1, 'b': 2})
    True
    >>> solve({'a': 1, 'b': 1})
    False

A collision would silently overwrite a reverse entry. Hashable values are required.

## 220 Compute a stock shortfall

Subtract inventory from demand. Run `python -m lessons.workshop 220`.

    >>> from collections import Counter
    >>> def solve(x):
    ...     return dict(Counter('aab') - Counter(x))
    >>> solve('ab')
    {'a': 1}
    >>> solve('aaabb')
    {}

Counter subtraction drops zero and negative quantities. Record surplus separately if needed.

## 221 Find the first unique symbol

Scan in original order after indexing frequencies. Run `python -m lessons.workshop 221`.

    >>> from collections import Counter
    >>> def solve(x):
    ...     counts = Counter(x)
    ...     return next((c for c in x if counts[c] == 1), None)
    >>> solve('aacb')
    'c'
    >>> solve('aabb') is None
    True

Two linear passes replace repeated searches. A stream needs replay or storage.
