# Time and scheduling

Run each example from the root with `python -m lessons.workshop NNN`, replacing NNN with its number.

## 067 Offset reconciliation

Compare instants after applying offsets. Try removing one offset to observe why inputs need a timezone contract.

    >>> from datetime import datetime
    >>> datetime.fromisoformat('2026-01-01T01:00+01:00') == datetime.fromisoformat('2026-01-01T00:00Z')
    True

An explicit offset resolves an instant without a timezone database. Comparing it to a naive local time cannot establish ordering.

    >>> try:
    ...     _ = datetime.fromisoformat('2026-01-01T01:00') < datetime.fromisoformat('2026-01-01T00:00Z')
    ... except TypeError:
    ...     print("rejected")
    rejected


## 068 Repeated wall times

Two local timestamps can have different offsets during a fall transition. Measure elapsed seconds using their absolute instants.

    >>> from datetime import datetime
    >>> a = datetime.fromisoformat('2026-10-25T02:30+02:00')
    >>> b = datetime.fromisoformat('2026-10-25T02:30+01:00')
    >>> (b-a).total_seconds()
    3600.0

Offset arithmetic resolves elapsed time without inferring local calendar rules. Dropping offsets incorrectly collapses the interval.

    >>> (b.replace(tzinfo=None)-a.replace(tzinfo=None)).total_seconds()==3600
    False


## 069 Month-end schedules

Clamp an invoice day to the last valid date. Compare February across leap and ordinary years.

    >>> from calendar import monthrange
    >>> [min(31,monthrange(y,m)[1]) for y,m in [(2024,2),(2025,2),(2025,4)]]
    [29, 28, 30]

## 070 Half-open windows

Assign each timestamp to one five-minute window. Verify that a boundary event enters only the new bucket.

    >>> seconds = [0,299,300,301,600]
    >>> [t//300 for t in seconds]
    [0, 0, 1, 1, 2]

## 071 Deadline propagation

Pass only remaining budget to a downstream stage. Clamp expired calls to zero and skip dispatch in that case.

    >>> deadline, per_call = 20, 6
    >>> [max(0,min(per_call,deadline-now)) for now in [10,18,23]]
    [6, 2, 0]
