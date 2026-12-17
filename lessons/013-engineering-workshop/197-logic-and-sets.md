# Logic and sets

[Workshop catalog](README.md) · [Fundamentals](README.md#fundamentals)

Predict each result before running it. Change one input and explain which rule still holds.

## 197 Require every capability

Check a prerequisite relation with set inclusion. Run `python -m lessons.workshop 197`.

    >>> def solve(x):
    ...     return {'read', 'write'} <= x
    >>> solve({'write', 'read', 'list'})
    True
    >>> solve({'read'})
    False

Additional capabilities are allowed and duplicate grants disappear.

## 198 Detect conflicting selections

Check whether a proposed color set avoids reserved labels. Run `python -m lessons.workshop 198`.

    >>> def solve(x):
    ...     return x.isdisjoint({'blue', 'green'})
    >>> solve({'red'})
    True
    >>> solve({'red', 'blue'})
    False

A single overlap ends the search. Case normalization belongs upstream.

## 199 Find changed members

Compare two snapshots without regard to order. Run `python -m lessons.workshop 199`.

    >>> def solve(x):
    ...     return sorted(x ^ {1, 2})
    >>> solve({2, 3})
    [1, 3]
    >>> solve({2, 1})
    []

Symmetric difference loses the direction of change. Sorting makes the output reproducible.

## 200 Expose vacuous truth

Require a nonempty list of positive samples. Run `python -m lessons.workshop 200`.

    >>> def solve(x):
    ...     return bool(x) and all(n > 0 for n in x)
    >>> solve([1, 2])
    True
    >>> solve([])
    False

Every predicate holds on an empty list in universal logic. The explicit guard encodes the extra requirement.

## 201 Validate exactly one choice

Count selected options in a Boolean list. Run `python -m lessons.workshop 201`.

    >>> def solve(x):
    ...     return sum(x) == 1
    >>> solve([False, True])
    True
    >>> solve([True, True, True])
    False

Odd parity would accept three choices. Numeric weights would violate the input contract.
