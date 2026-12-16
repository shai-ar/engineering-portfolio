# Vectors and matrices

[Workshop catalog](README.md) · [Fundamentals](README.md#fundamentals)

Predict each result before running it. Change one input and explain which rule still holds.

## 237 Check orthogonality

Use a dot product to test perpendicular directions. Run `python -m lessons.workshop 237`.

    >>> def solve(x):
    ...     return sum(a*b for a, b in zip((2, 1), x, strict=True)) == 0
    >>> solve((1, -2))
    True
    >>> solve((1, 2))
    False

Strict pairing rejects dimension mismatch. The zero vector has no direction.

## 238 Compute Manhattan distance

Count unit moves on an unobstructed grid. Run `python -m lessons.workshop 238`.

    >>> def solve(x):
    ...     return sum(abs(a-b) for a, b in zip((1, 2), x, strict=True))
    >>> solve((4, -2))
    7
    >>> solve((1, 2))
    0

Axis distances add when diagonal moves are forbidden. Walls can lengthen the path.

## 239 Normalize a direction

Divide each component by Euclidean length. Run `python -m lessons.workshop 239`.

    >>> from math import hypot
    >>> def solve(x):
    ...     return tuple(v / length for v in x) if (length := hypot(*x)) else None
    >>> solve((3, 4))
    (0.6, 0.8)
    >>> solve((0, 0)) is None
    True

Guard zero before dividing. Floating results may need tolerance for comparisons.

## 240 Transpose rectangular rows

Read columns as rows. Run `python -m lessons.workshop 240`.

    >>> def solve(x):
    ...     return list(zip(*x, strict=True))
    >>> solve([[1, 2], [3, 4]])
    [(1, 3), (2, 4)]
    >>> solve([[], []])
    []

Strict zip rejects ragged data. Empty columns leave no record of the original row count.

## 241 Detect a singular matrix

Compute the determinant of a two-by-two matrix in row order. Run `python -m lessons.workshop 241`.

    >>> def solve(x):
    ...     return x[0]*x[3] - x[1]*x[2] == 0
    >>> solve((1, 2, 2, 4))
    True
    >>> solve((1, 2, 2, 5))
    False

Zero means dependent rows. Exact equality suits integer coefficients.
