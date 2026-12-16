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

A FIFO keeps admission predictable at the cost of rejecting bursts. A drained queue cannot produce an extra job.

    >>> try:
    ...     _ = q.get()
    ... except IndexError:
    ...     print("rejected")
    rejected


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

A semaphore reserves local capacity without queueing. It cannot provide fairness across processes and rejects nonpositive pool sizes.

    >>> try:
    ...     _ = Bulkhead(0)
    ... except ValueError:
    ...     print("rejected")
    rejected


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

A capped bucket admits bursts with constant state. Time must be monotonic. The long idle period cannot fund three simultaneous admissions.

    >>> admitted.count(7)>2
    False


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

A deque rotates sources without preloading their items. One blocking iterator can still stall the whole scheduler. The long source cannot monopolize the first round.

    >>> output[:2]==['a','b']
    False


## 096 Queue occupancy

Compute average work in progress from item residence times in a fully observed interval. For overlapping intervals occupancy can exceed one.

    >>> visits = [(0,4),(1,5),(2,3)]
    >>> area = sum(end-start for start,end in visits)
    >>> area/5, round(len(visits)/5*(area/len(visits)), 3)
    (1.8, 1.8)

A residence-time sum avoids polling but assumes complete intervals. Ignoring overlap would wrongly cap occupancy at one.

    >>> area<=5
    False
