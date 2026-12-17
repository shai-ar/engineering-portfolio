# Text representation

[Workshop catalog](README.md) · [Fundamentals](README.md#fundamentals)

Predict each result before running it. Change one input and explain which rule still holds.

## 202 Measure encoded length

Budget bytes for a text field. Run `python -m lessons.workshop 202`.

    >>> def solve(x):
    ...     return len(x), len(x.encode('utf-8'))
    >>> solve('cat')
    (3, 3)
    >>> solve('é')
    (1, 2)

Python counts code points while UTF-8 uses variable width. Neither count measures display columns.

## 203 Compare canonical accents

Compare composed and decomposed text. Run `python -m lessons.workshop 203`.

    >>> from unicodedata import normalize
    >>> def solve(x):
    ...     return normalize('NFC', x) == 'é'
    >>> solve('e\u0301')
    True
    >>> solve('e')
    False

Canonical normalization preserves accents and allocates a normalized value. It does not resolve visually similar letters.

## 204 Match caseless labels

Build a case-insensitive lookup key. Run `python -m lessons.workshop 204`.

    >>> def solve(x):
    ...     return x.casefold() == 'strasse'
    >>> solve('Straße')
    True
    >>> solve('Strase')
    False

Folding can expand one character into two. Keep original text for presentation.

## 205 Separate one assignment

Split only at the first delimiter. Run `python -m lessons.workshop 205`.

    >>> def solve(x):
    ...     return x.partition('=')
    >>> solve('a=b=c')
    ('a', '=', 'b=c')
    >>> solve('a')
    ('a', '', '')

The middle component distinguishes a missing delimiter from an empty value. Quoting rules require a parser.

## 206 Restrict decimal identifiers

Accept ASCII decimal IDs while preserving leading zeros. Run `python -m lessons.workshop 206`.

    >>> def solve(x):
    ...     return x.isascii() and x.isdecimal()
    >>> solve('012')
    True
    >>> solve('²')
    False

Unicode digit predicates alone can admit characters outside a wire format.
