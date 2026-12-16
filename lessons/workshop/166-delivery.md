# Distributed delivery

## 166 Contiguous checkpoints

Run `python -m lessons.workshop 166` from the portfolio root.

Advance only through completed offsets. This tolerates out-of-order workers but a missing offset stalls progress until repaired.

    >>> def checkpoint(done):
    ...     cursor = 0
    ...     while cursor+1 in done:
    ...         cursor += 1
    ...     return cursor
    >>> checkpoint({3,2,1})
    3
    >>> checkpoint({1,3,4})
    1

## 167 Rendezvous placement

Run `python -m lessons.workshop 167` from the portfolio root.

Choose the node with the highest per-key digest. Removing an unrelated node preserves placement. Scanning every node costs linear time per key.

    >>> from hashlib import sha256
    >>> def owner(nodes):
    ...     return max(nodes,key=lambda n:sha256(('order7:'+n).encode()).digest(),default=None)
    >>> nodes = {'a','b','c'}
    >>> winner = owner(nodes)
    >>> owner({winner,'a'} & nodes)==winner
    True
    >>> owner(nodes-{winner})==winner, owner(set()) is None
    (False, True)

## 168 Duplicate quorum votes

Run `python -m lessons.workshop 168` from the portfolio root.

Count distinct eligible voters per proposal. This prevents a repeated response from constituting a majority. The example assumes authenticated membership and one term.

    >>> members = {'a','b','c','d','e'}
    >>> def majority(votes):
    ...     return len(members.intersection(votes))>len(members)//2
    >>> majority(['a','c','e'])
    True
    >>> majority(['a','a','b','unknown'])
    False
