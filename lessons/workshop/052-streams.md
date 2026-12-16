# Streaming computations

Run each example from the root with `python -m lessons.workshop NNN`, replacing NNN with its number.

## 052 Online mean

Use one accumulator and an observation count. Compare the result to a batch average.

    >>> mean = 0
    >>> for n,x in enumerate([2,4,9],1):
    ...     mean += (x-mean)/n
    >>> mean
    5.0

## 053 Sample variance

Accumulate squared deviations around a changing mean. Compare dividing by n with dividing by n minus one.

    >>> mean = m2 = 0
    >>> for n,x in enumerate([2,4,6],1):
    ...     d = x-mean
    ...     mean += d/n
    ...     m2 += d*(x-mean)
    >>> m2/(n-1)
    4.0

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

## 055 Smoothing a spike

Weight recent measurements more heavily. Change the smoothing coefficient and inspect the decay.

    >>> estimate, trace = 0, []
    >>> for x in [0,8,0,0]:
    ...     estimate += 0.5*(x-estimate)
    ...     trace.append(estimate)
    >>> trace
    [0.0, 4.0, 2.0, 1.0]

## 056 Exact histogram merging

Combine partition counts without replaying raw observations. Check that the total equals both stream lengths.

    >>> from collections import Counter
    >>> counts = Counter('abba') + Counter('bcc')
    >>> sorted(counts.items()), counts.total()
    ([('a', 2), ('b', 3), ('c', 2)], 7)
