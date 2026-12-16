# Data pipeline quality

Run each example from the root with `python -m lessons.workshop NNN`, replacing NNN with its number.

## 117 Schema drift

Separate missing fields from unexpected additions. Decide which differences should block ingestion.

    >>> expected = {'id','value','unit'}
    >>> received = {'id','value','source'}
    >>> sorted(expected-received), sorted(received-expected)
    (['unit'], ['source'])

Set comparison ignores field order for a cheap compatibility check. It cannot detect type changes. The incoming row must fail the required-field check.

    >>> expected.issubset(received)
    False


## 118 Quarantining invalid rows

Preserve source positions while routing malformed rows away from aggregation. Include a boolean to test strict typing.

    >>> rows = [3,None,-2,True,5]
    >>> bad = [i for i,v in enumerate(rows) if type(v) is not int or v<0]
    >>> bad, sum(v for i,v in enumerate(rows) if i not in bad)
    ([1, 2, 3], 8)

Retaining invalid row positions enables correction but grows with failures. A boolean must never be treated as a measured unit.

    >>> True in [v for i,v in enumerate(rows) if i not in bad and type(v) is bool]
    False


## 119 Watermark lateness

Allow three ticks of disorder behind the largest timestamp observed so far. Compare strict and inclusive cutoffs.

    >>> latest, late = 0, []
    >>> for t in [5,9,6,4,12,8]:
    ...     latest = max(t,latest)
    ...     if t<latest-3:
    ...         late.append(t)
    >>> late
    [4, 8]

A single high-water mark costs constant state but can discard useful late arrivals. An event exactly at the tolerance boundary must survive.

    >>> 6 in late
    False


## 120 Join fanout

A duplicated dimension key multiplies a fact during a join. Compare input and output totals before publishing.

    >>> facts = [('a',8),('b',2)]
    >>> dimension = [('a','east'),('a','west'),('b','north')]
    >>> sum(v for k,v in facts), sum(v for k,v in facts for key,_ in dimension if key==k)
    (10, 18)

Nested iteration preserves all matches at quadratic cost. Detect the duplicate dimension key before relying on a many-to-one join.

    >>> len(dict(dimension))==len(dimension)
    False


## 121 Stable partitioning

Route keys with a specified digest instead of a process-dependent hash. Change the partition count and compare placement.

    >>> from hashlib import sha256
    >>> def shard(value):
    ...     return int.from_bytes(sha256(value.encode()).digest()[:4],'big')%4
    >>> [shard(x) for x in ('a','c','a')]
    [2, 3, 2]

Hashing avoids a routing registry but resizing moves records. Different keys can collide, so the partition cannot stand in for identity.

    >>> shard('a')!=shard('b')
    False
