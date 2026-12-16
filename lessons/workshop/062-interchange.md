# Interchange contracts

Run each example from the root with `python -m lessons.workshop NNN`, replacing NNN with its number.

## 062 Quoted CSV fields

Parse a comma inside a quoted field. Compare the result with a naive string split.

    >>> import csv
    >>> next(csv.reader(['x,"north,west",2']))
    ['x', 'north,west', '2']

A stateful parser handles escaped delimiters at extra parsing cost. Strict mode is required to reject unterminated quoted input.

    >>> try:
    ...     _ = next(csv.reader(['"open'],strict=True))
    ... except csv.Error:
    ...     print("rejected")
    rejected


## 063 Duplicate JSON members

Preserve pairs before converting to a mapping. Detect duplicates that a last-value parser would hide.

    >>> import json
    >>> pairs = json.loads('{"qty":2,"qty":9}', object_pairs_hook=list)
    >>> len(pairs), len(dict(pairs))
    (2, 1)

Retaining the pairs allows duplicate detection but costs another traversal. Compare an unambiguous object before applying the rejection rule.

    >>> len(json.loads('{"qty":2}',object_pairs_hook=list)) == 1
    True


## 064 Decimal precision

Parse a monetary number without an intermediate binary float. Try converting a float to Decimal after parsing.

    >>> from decimal import Decimal
    >>> import json
    >>> json.loads('0.1', parse_float=Decimal)*3
    Decimal('0.3')

Decimal parsing preserves scale for monetary inputs but needs a rounding policy. The default binary parser misses exact equality.

    >>> json.loads('0.1')*3 == 0.3
    False


## 065 URL query multiplicity

Keep repeated filters and distinguish a blank value from an absent key. Toggle keep_blank_values.

    >>> from urllib.parse import parse_qs
    >>> parse_qs('tag=red&tag=blue&cursor=', keep_blank_values=True)
    {'tag': ['red', 'blue'], 'cursor': ['']}

Grouping keys simplifies lookup but loses interleaving across keys. A strict parser can reject a bare parameter.

    >>> try:
    ...     _ = parse_qs('missing',strict_parsing=True)
    ... except ValueError:
    ...     print("rejected")
    rejected


## 066 Canonical fixture bytes

Sort keys and remove optional whitespace before comparing fixture bytes. This recipe assumes simple string keys and integer values.

    >>> import json
    >>> def encode(row):
    ...     return json.dumps(row, sort_keys=True, separators=(',',':')).encode()
    >>> encode({'b':2,'a':1}) == encode({'a':1,'b':2})
    True

Sorting adds work and assumes serializable inputs. A set has no canonical ordering in this encoder.

    >>> try:
    ...     _ = encode({'x':{1,2}})
    ... except TypeError:
    ...     print("rejected")
    rejected
