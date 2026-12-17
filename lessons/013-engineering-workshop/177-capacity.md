# Architecture sizing and recovery

## 177 Serial dependency availability

Run `python -m lessons.workshop 177` from the portfolio root.

Multiply independent availability probabilities to estimate an end-to-end ceiling. Correlated failures invalidate the estimate.

    >>> from math import prod
    >>> def meets(parts):
    ...     return prod(parts)>=0.999
    >>> meets([0.9999,0.9999])
    True
    >>> meets([0.999,0.999])
    False

## 178 Fan-out tail amplification

Run `python -m lessons.workshop 178` from the portfolio root.

A join waits for every branch. Estimate the chance of meeting a deadline under independent identical latency distributions. Shared bottlenecks need traces.

    >>> def acceptable(branches):
    ...     return 0.99**branches>=0.95
    >>> acceptable(3)
    True
    >>> acceptable(10)
    False

## 179 Recovery point objective

Run `python -m lessons.workshop 179` from the portfolio root.

Select the newest completed snapshot before an outage. Frequent copies reduce exposure but increase storage traffic. Restore duration is a separate constraint.

    >>> def within_rpo(copies,outage,limit):
    ...     usable = [t for t in copies if t<=outage]
    ...     return bool(usable) and outage-max(usable)<=limit
    >>> within_rpo([0,5,10],12,3)
    True
    >>> within_rpo([0,5,15],12,3), within_rpo([],12,3)
    (False, False)

## 180 Backlog drain planning

Run `python -m lessons.workshop 180` from the portfolio root.

Reserve spare throughput for replay while live traffic continues. A constant-rate approximation ignores bursts and per-item cost variance.

    >>> from math import ceil
    >>> def recovery_minutes(backlog,capacity,live):
    ...     return ceil(backlog/(capacity-live)) if capacity>live else None
    >>> recovery_minutes(101,50,30)
    6
    >>> recovery_minutes(101,30,30) is None
    True

## 181 Cost break-even

Run `python -m lessons.workshop 181` from the portfolio root.

Compare fixed reserved capacity with metered execution. Include a feasibility ceiling before choosing a cheaper plan. Prices are synthetic and omit transfer fees.

    >>> def choose(jobs):
    ...     if jobs>1000:
    ...         return 'resize'
    ...     return 'reserved' if 100+jobs<3*jobs else 'metered'
    >>> choose(20), choose(80)
    ('metered', 'reserved')
    >>> choose(1200)
    'resize'
