# Discrete mathematics

[Workshop catalog](README.md) · [Fundamentals](README.md#fundamentals)

Predict each result before running it. Change one input and explain which rule still holds.

## 232 Find a common tile size

Tile two integer lengths without cutting. Run `python -m lessons.workshop 232`.

    >>> from math import gcd
    >>> def solve(x):
    ...     return gcd(18, x)
    >>> solve(12)
    6
    >>> solve(7)
    1

The greatest common divisor gives the largest exact unit. Coprime lengths force unit tiles.

## 233 Synchronize two cycles

Find when periodic tasks coincide again. Run `python -m lessons.workshop 233`.

    >>> from math import lcm
    >>> def solve(x):
    ...     return lcm(6, x)
    >>> solve(4)
    12
    >>> solve(0)
    0

The least common multiple assumes a shared starting phase. A zero period has no positive recurrence here.

## 234 Count unordered teams

Select members without repetition. Run `python -m lessons.workshop 234`.

    >>> from math import comb
    >>> def solve(x):
    ...     return comb(4, x)
    >>> solve(2)
    6
    >>> solve(5)
    0

Counting avoids materializing teams. More seats than members yields no feasible team.

## 235 Count ordered assignments

Allocate distinct roles from four candidates. Run `python -m lessons.workshop 235`.

    >>> from math import perm
    >>> def solve(x):
    ...     return perm(4, x)
    >>> solve(2)
    12
    >>> solve(0)
    1

Order doubles the two-person team count. There is one empty assignment.

## 236 Test a perfect square

Check an exact square using a truncated integer root. Run `python -m lessons.workshop 236`.

    >>> from math import isqrt
    >>> def solve(x):
    ...     return isqrt(x) ** 2 == x
    >>> solve(81)
    True
    >>> solve(80)
    False

This avoids floating rounding. Negative inputs require a separate rule.
