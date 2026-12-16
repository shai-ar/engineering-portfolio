# Integer arithmetic

[Workshop catalog](README.md) · [Fundamentals](README.md#fundamentals)

Predict each result before running it. Change one input and explain which rule still holds.

## 182 Divide a signed offset

Locate a byte relative to a page boundary. Run `python -m lessons.workshop 182`.

    >>> def solve(x):
    ...     return divmod(x, 4)
    >>> solve(9)
    (2, 1)
    >>> solve(-1)
    (-1, 3)

Floor division keeps the offset nonnegative for a positive page size. Check that four times the page plus the offset recovers the input.

## 183 Round up a batch count

Allocate eight seats per batch. Run `python -m lessons.workshop 183`.

    >>> def solve(x):
    ...     return -(-x // 8)
    >>> solve(17)
    3
    >>> solve(16)
    2

Negating floor division preserves exact multiples without a floating point conversion. Negative counts are outside this model.

## 184 Wrap a circular index

Advance a cursor through five slots. Run `python -m lessons.workshop 184`.

    >>> def solve(x):
    ...     return (x + 1) % 5
    >>> solve(2)
    3
    >>> solve(4)
    0

Modulo bounds the index but cannot tell a full queue from an empty one.

## 185 Detect an unsigned overflow

Check an eight-bit sum before storing it. Run `python -m lessons.workshop 185`.

    >>> def solve(x):
    ...     return 0 <= x + 7 < 256
    >>> solve(248)
    True
    >>> solve(249)
    False

Python keeps the carry. Masking the sum first would destroy that evidence.

## 186 Count decimal places

Size a digit field without a sign. Run `python -m lessons.workshop 186`.

    >>> def solve(x):
    ...     return len(str(abs(x)))
    >>> solve(-120)
    3
    >>> solve(0)
    1

Conversion allocates a string but avoids logarithms at zero and powers of ten. Use ordinary sized integers.
