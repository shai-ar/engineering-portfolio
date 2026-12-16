# Interchange contracts

Run each example from the root with `python -m lessons.workshop NNN`, replacing NNN with its number.

## 062 Quoted CSV fields

Parse a comma inside a quoted field. Compare the result with a naive string split.

    >>> import csv
    >>> next(csv.reader(['x,"north,west",2']))
    ['x', 'north,west', '2']

## 063 Duplicate JSON members

Preserve pairs before converting to a mapping. Detect duplicates that a last-value parser would hide.

    >>> import json
    >>> pairs = json.loads('{"qty":2,"qty":9}', object_pairs_hook=list)
    >>> len(pairs), len(dict(pairs))
    (2, 1)

## 064 Decimal precision

Parse a monetary number without an intermediate binary float. Try converting a float to Decimal after parsing.

    >>> from decimal import Decimal
    >>> import json
    >>> json.loads('0.1', parse_float=Decimal)*3
    Decimal('0.3')

## 065 URL query multiplicity

Keep repeated filters and distinguish a blank value from an absent key. Toggle keep_blank_values.

    >>> from urllib.parse import parse_qs
    >>> parse_qs('tag=red&tag=blue&cursor=', keep_blank_values=True)
    {'tag': ['red', 'blue'], 'cursor': ['']}

## 066 Canonical fixture bytes

Sort keys and remove optional whitespace before comparing fixture bytes. This recipe assumes simple string keys and integer values.

    >>> import json
    >>> def encode(row):
    ...     return json.dumps(row, sort_keys=True, separators=(',',':')).encode()
    >>> encode({'b':2,'a':1}) == encode({'a':1,'b':2})
    True
