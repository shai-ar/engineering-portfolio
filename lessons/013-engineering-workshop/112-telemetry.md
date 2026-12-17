# Operational measurements

Run each example from the root with `python -m lessons.workshop NNN`, replacing NNN with its number.

## 112 Bounded route labels

Record many unknown paths. Verify that unique resource identifiers do not become metric dimensions.

    >>> from distributed.telemetry import Metrics
    >>> m = Metrics()
    >>> for n in range(25):
    ...     m.record('GET','/items/'+str(n),404,0.1)
    >>> m.counts
    {('GET', 'other', '4xx'): 25}

Route bucketing keeps counters small but loses per-path diagnosis. The aggregate export must never include a raw item path.

    >>> '/items/' in m.render()
    False

## 113 Cumulative duration

Derive mean service time from matching sums and counts. Keep status groups separate when computing means.

    >>> from distributed.telemetry import Metrics
    >>> m = Metrics()
    >>> for dt in [0.125,0.375]:
    ...     m.record('POST','/orders',201,dt)
    >>> key = ('POST','/orders','2xx')
    >>> m.seconds[key]/m.counts[key]
    0.25

Matching duration and count labels permit a cheap mean but hide tail latency. An unobserved status has no valid denominator.

    >>> try:
    ...     _ = m.seconds[('POST','/orders','5xx')]
    ... except KeyError:
    ...     print("rejected")
    rejected

## 114 Counter resets

Compute increments across a process restart. Assume the new counter starts at zero and the reset is observed.

    >>> from itertools import pairwise
    >>> samples = [10,14,2,5]
    >>> sum(b-a if b>=a else b for a,b in pairwise(samples))
    9

Monitoring adjacent samples handles a visible reset but misses traffic between samples. A naive endpoint subtraction can even be negative.

    >>> samples[-1]-samples[0]>=0
    False

## 115 Trace format checks

Compare lowercase hexadecimal IDs with truncated and malformed inputs. Passing syntax alone establishes no trust.

    >>> from distributed.telemetry import valid_trace
    >>> [valid_trace(v) for v in ['a'*32,'a'*31,'g'*32,None]]
    [True, False, False, False]

A strict validator filters malformed labels before correlation. It cannot prove origin or uniqueness. Reject missing input without raising.

    >>> valid_trace('')
    False

## 116 Tail latency

Compute nearest-rank percentiles. Explain why a single slow request disappears from p95 for twenty observations.

    >>> from math import ceil
    >>> samples = sorted([90]+[2]*19)
    >>> def percentile(values, p):
    ...     if not values or not 0 < p <= 100:
    ...         raise ValueError("empty sample or invalid percentile")
    ...     return sorted(values)[ceil(len(values)*p/100)-1]
    >>> [percentile(samples, p) for p in (50,95,99)]
    [2, 2, 90]

Sorting provides exact order statistics at the cost of retaining every observation. An empty sample has no percentile.

    >>> try:
    ...     _ = percentile([], 95)
    ... except ValueError:
    ...     print("rejected")
    rejected
