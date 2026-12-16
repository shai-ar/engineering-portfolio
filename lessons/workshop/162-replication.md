# Replication and coordination

## 162 Fencing tokens

Run `python -m lessons.workshop 162` from the portfolio root.

A resource tracks the highest lease epoch observed and refuses stale writers. This requires durable epochs from a trusted allocator.

    >>> state = {'epoch':1,'value':0}
    >>> def write(epoch,value):
    ...     if epoch<state['epoch']:
    ...         return False
    ...     state.update(epoch=epoch,value=value)
    ...     return True
    >>> write(3,8)
    True
    >>> write(2,7), state['value']
    (False, 8)

## 163 Grow-only counters

Run `python -m lessons.workshop 163` from the portfolio root.

Merge per-replica counters by componentwise maximum. Replaying a snapshot is safe but each replica needs its own slot and decrements are unsupported.

    >>> def merge(a,b):
    ...     return tuple(max(x,y) for x,y in zip(a,b,strict=True))
    >>> merged = merge((3,0),(1,4))
    >>> sum(merged)
    7
    >>> merge(merged,(2,1)) == (2,1)
    False

## 164 Vector-clock conflicts

Run `python -m lessons.workshop 164` from the portfolio root.

Compare all components to distinguish causality from concurrent changes. Clock width grows with participants and does not choose a conflict winner.

    >>> def precedes(a,b):
    ...     return a!=b and all(x<=y for x,y in zip(a,b,strict=True))
    >>> precedes((1,1),(1,2))
    True
    >>> precedes((1,2),(2,1)), precedes((2,1),(1,2))
    (False, False)

## 165 Read-your-writes routing

Run `python -m lessons.workshop 165` from the portfolio root.

Route reads to a replica whose applied offset covers the client watermark. Rejecting lagging replicas costs availability and assumes one ordered log.

    >>> def route(offsets, required):
    ...     return next((k for k,v in offsets.items() if v>=required),'wait')
    >>> nodes = {'west':5,'east':8}
    >>> route(nodes,7)
    'east'
    >>> route(nodes,9)
    'wait'
