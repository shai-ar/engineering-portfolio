# Software verification techniques

Run each example from the root with `python -m lessons.workshop NNN`, replacing NNN with its number.

## 142 Round-trip property

Enumerate a small input space and check that serialization preserves values. Include empty and Unicode strings.

    >>> from itertools import product
    >>> import json
    >>> samples = [''.join(p) for size in range(4) for p in product('aΩ',repeat=size)]
    >>> len(samples), all(json.loads(json.dumps(x))==x for x in samples)
    (15, True)

Exhaustive enumeration is feasible only for tiny domains. JSON loses tuple identity, a counterexample to extending this property to arbitrary containers.

    >>> json.loads(json.dumps((1,2)))==(1,2)
    False


## 143 Metamorphic testing

Scale every edge by a positive constant. The shortest distances must scale by the same factor.

    >>> from lab.algorithms import shortest_paths
    >>> def distances(k):
    ...     return shortest_paths({'a':[('b',4*k),('c',k)],'c':[('b',k)]},'a')
    >>> distances(3) == {key:3*v for key,v in distances(1).items()}
    True

A scaling relation tests many outputs without an exact oracle but assumes valid nonnegative weights. Negative scaling must fail.

    >>> try:
    ...     _ = distances(-1)
    ... except ValueError:
    ...     print("rejected")
    rejected


## 144 Differential testing

Compare an optimized lookup with a simple counting oracle, including duplicate and absent keys.

    >>> from bisect import bisect_left
    >>> xs = [-1,0,0,2,5]
    >>> [i for i in range(-2,7) if bisect_left(xs,i)!=sum(v<i for v in xs)]
    []

A slow independent oracle is useful on small cases but assumes the same ordering contract. Break the sort order to demonstrate a discrepancy.

    >>> bisect_left([2,0],1)==sum(x<1 for x in [2,0])
    False


## 145 Boundary mutation

Find the smallest observation distinguishing inclusive and exclusive limits. Check whether typical interior examples notice the change.

    >>> baseline = lambda n: n<=10
    >>> mutant = lambda n: n<10
    >>> [n for n in range(8,13) if baseline(n)!=mutant(n)]
    [10]

A seeded defect probes sensitivity to boundary mistakes but says little about unrelated defects. A suite missing the exact edge cannot distinguish these predicates.

    >>> any(baseline(x)!=mutant(x) for x in (9,11))
    False


## 146 Injected dependency failure

Simulate a transient read failure without wall-clock delay. Verify both invocation count and scheduled delays.

    >>> from unittest.mock import Mock
    >>> from lab.distributed_examples import retry
    >>> read = Mock(side_effect=[TimeoutError(),7])
    >>> delays = []
    >>> retry(read,2,delays.append), read.call_count, delays
    (7, 2, [1])

A mock gives precise control over attempts but cannot measure real elapsed time. Permanent errors must escape the retry loop immediately.

    >>> try:
    ...     _ = retry(Mock(side_effect=ValueError()),2,delays.append)
    ... except ValueError:
    ...     print("rejected")
    rejected
