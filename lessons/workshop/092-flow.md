# Flow control and admission

Run each example from the root with `python -m lessons.workshop NNN`, replacing NNN with its number.

## 092 Bounded backlog

Reject overflow without displacing queued work. Increase capacity by one to admit the third item.

    >>> from lab.industry_patterns import BoundedQueue
    >>> q = BoundedQueue(2)
    >>> q.put('a')
    >>> q.put('b')
    >>> try:
    ...     q.put('c')
    ... except RuntimeError as error:
    ...     print(error,q.get(),q.get())
    queue full a b

## 093 Bulkhead cleanup

Exhaust a one-slot pool and verify release during exception unwinding. Try separate pools for independent workloads.

    >>> from lab.industry_patterns import Bulkhead
    >>> pool = Bulkhead(1)
    >>> try:
    ...     with pool.slot(), pool.slot():
    ...         pass
    ... except RuntimeError as error:
    ...     with pool.slot():
    ...         print(error,'then admitted')
    capacity exhausted then admitted

## 094 Token refill

Simulate burst capacity and elapsed-time refill. An idle interval cannot accumulate more tokens than capacity.

    >>> tokens, previous, admitted = 2, 0, []
    >>> for t in [0,0,0,1,7,7,7]:
    ...     tokens = min(2,tokens+t-previous)
    ...     previous = t
    ...     if tokens:
    ...         tokens -= 1
    ...         admitted.append(t)
    >>> admitted
    [0, 0, 1, 7, 7]

## 095 Fair rotation

Take one job per nonempty stream per round. Compare with draining the longest stream first.

    >>> from collections import deque
    >>> active = deque([iter('abc'),iter('XY')])
    >>> output = []
    >>> while active:
    ...     stream = active.popleft()
    ...     item = next(stream,None)
    ...     if item is not None:
    ...         output.append(item)
    ...         active.append(stream)
    >>> ''.join(output)
    'aXbYc'

## 096 Queue occupancy

Compute average work in progress from item residence times in a fully observed interval. For overlapping intervals occupancy can exceed one.

    >>> visits = [(0,4),(1,5),(2,3)]
    >>> area = sum(end-start for start,end in visits)
    >>> area/5, len(visits)/5*(area/len(visits))
    (1.8, 1.7999999999999998)
