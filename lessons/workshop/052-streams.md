# Streaming computations

Run each example from the root with `python -m lessons.workshop NNN`, replacing NNN with its number.

## 052 Online mean

Use one accumulator and an observation count. Compare the result to a batch average.

    >>> mean = 0
    >>> for n,x in enumerate([2,4,9],1):
    ...     mean += (x-mean)/n
    >>> mean
    5.0

A single accumulator saves storage but loses the ability to recompute after corrections. Reject the empty stream rather than invent a mean.

    >>> try:
    ...     _ = __import__('statistics').mean([])
    ... except __import__('statistics').StatisticsError:
    ...     print("rejected")
    rejected


## 053 Sample variance

Accumulate squared deviations around a changing mean. Compare dividing by n with dividing by n minus one.

    >>> mean = m2 = 0
    >>> for n,x in enumerate([2,4,6],1):
    ...     d = x-mean
    ...     mean += d/n
    ...     m2 += d*(x-mean)
    >>> m2/(n-1)
    4.0

The online second moment avoids buffering all observations. Sample variance is undefined for a singleton because there are no remaining degrees of freedom.

    >>> try:
    ...     _ = __import__('statistics').variance([3])
    ... except __import__('statistics').StatisticsError:
    ...     print("rejected")
    rejected


## 054 Sliding totals

Expire the oldest reading before adding another. Increase the window width and predict the warm-up length.

    >>> from collections import deque
    >>> window, totals, total = deque(), [], 0
    >>> for x in [1,3,5,7,9]:
    ...     total += x
    ...     window.append(x)
    ...     if len(window)>3:
    ...         total -= window.popleft()
    ...     if len(window)==3:
    ...         totals.append(total)
    >>> totals
    [9, 15, 21]

A bounded deque trades memory for constant-time eviction. The first reading must no longer contribute to the last total.

    >>> totals[-1] == sum([1,3,5,7,9])
    False


## 055 Smoothing a spike

Weight recent measurements more heavily. Change the smoothing coefficient and inspect the decay.

    >>> estimate, trace = 0, []
    >>> for x in [0,8,0,0]:
    ...     estimate += 0.5*(x-estimate)
    ...     trace.append(estimate)
    >>> trace
    [0.0, 4.0, 2.0, 1.0]

A recursive filter needs only its last estimate. It dampens noise but lags a sudden change and cannot reproduce the full spike.

    >>> max(trace)==8
    False


## 056 Exact histogram merging

Combine partition counts without replaying raw observations. Check that the total equals both stream lengths.

    >>> from collections import Counter
    >>> counts = Counter('abba') + Counter('bcc')
    >>> sorted(counts.items()), counts.total()
    ([('a', 2), ('b', 3), ('c', 2)], 7)

A counter merges independently computed bins but memory grows with distinct keys. Missing labels have no observations.

    >>> counts['missing']
    0
