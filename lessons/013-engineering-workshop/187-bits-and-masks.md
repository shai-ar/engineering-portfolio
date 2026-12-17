# Bits and masks

[Workshop catalog](README.md) · [Fundamentals](README.md#fundamentals)

Predict each result before running it. Change one input and explain which rule still holds.

## 187 Isolate the lowest set bit

Find the smallest active flag. Run `python -m lessons.workshop 187`.

    >>> def solve(x):
    ...     return x & -x
    >>> solve(12)
    4
    >>> solve(0)
    0

Negation complements lower bits and adds one. Zero has no active flag.

## 188 Recognize powers of two

Subtracting one clears the lowest set bit and flips lower zeros. Run `python -m lessons.workshop 188`.

    >>> def solve(x):
    ...     return x > 0 and x & (x - 1) == 0
    >>> solve(16)
    True
    >>> solve(0)
    False

The positivity guard excludes the empty bit pattern.

## 189 Extract a packed field

Decode bits two through four of a status byte. Run `python -m lessons.workshop 189`.

    >>> def solve(x):
    ...     return (x >> 2) & 7
    >>> solve(0b11101100)
    3
    >>> solve(0b11100011)
    0

Shift before masking to discard adjacent fields. Bit positions count from zero.

## 190 Measure Hamming distance

Compare two four-bit labels. Run `python -m lessons.workshop 190`.

    >>> def solve(x):
    ...     return (x ^ 0b1010).bit_count()
    >>> solve(0b0011)
    2
    >>> solve(0b1010)
    0

XOR marks disagreements and population count totals them. This assumes unsigned labels of the same width.

## 191 Decode a signed byte

Cross the sign boundary in two’s complement. Run `python -m lessons.workshop 191`.

    >>> def solve(x):
    ...     return x - 256 if x >= 128 else x
    >>> solve(127)
    127
    >>> solve(128)
    -128

The top half of the byte range represents negatives. Validate the byte range separately.
