# Numerical precision

[Workshop catalog](README.md) · [Fundamentals](README.md#fundamentals)

Predict each result before running it. Change one input and explain which rule still holds.

## 192 Compare measured quantities

Compare a sum against a measurement. Run `python -m lessons.workshop 192`.

    >>> from math import isclose
    >>> def solve(x):
    ...     return isclose(x, 0.3, rel_tol=1e-9)
    >>> solve(0.1 + 0.2)
    True
    >>> solve(0.3001)
    False

Relative tolerance scales with magnitude. Near zero a domain-specific absolute tolerance may also be necessary.

## 193 Round a decimal tie

Round two exact ties to cents. Run `python -m lessons.workshop 193`.

    >>> from decimal import Decimal, ROUND_HALF_EVEN
    >>> def solve(x):
    ...     return Decimal(x).quantize(Decimal('0.01'), rounding=ROUND_HALF_EVEN)
    >>> solve('1.235')
    Decimal('1.24')
    >>> solve('1.245')
    Decimal('1.24')

The even neighbor changes direction between cases. Construct decimals from text to preserve the intended tie.

## 194 Recover a cancellation residual

Compare naive left-to-right addition with partial sums. Run `python -m lessons.workshop 194`.

    >>> from math import fsum
    >>> from functools import reduce
    >>> from operator import add
    >>> def solve(x):
    ...     return reduce(add, x), fsum(x)
    >>> solve([1., 2., -1.])
    (2.0, 2.0)
    >>> solve([1e16, 1., -1e16])
    (0.0, 1.0)

A small term can disappear before cancellation. Extra bookkeeping improves accuracy for finite values.

## 195 Reduce a rational share

Find the smallest equal partition for a share of twelve. Run `python -m lessons.workshop 195`.

    >>> from fractions import Fraction
    >>> def solve(x):
    ...     return Fraction(x, 12).denominator
    >>> solve(8)
    3
    >>> solve(0)
    1

Common factors cancel exactly. Large numerators increase integer arithmetic cost.

## 196 Reject nonfinite samples

Filter readings before aggregation. Run `python -m lessons.workshop 196`.

    >>> from math import isfinite
    >>> def solve(x):
    ...     return isfinite(float(x))
    >>> solve('3.5')
    True
    >>> solve('nan')
    False

Parsing accepts special floating values. Malformed strings still need separate error handling.
