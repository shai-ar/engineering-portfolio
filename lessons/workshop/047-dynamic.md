# Dynamic programming and greedy choices

Run each example from the root with `python -m lessons.workshop NNN`, replacing NNN with its number.

## 047 Minimum coins

Compare optimal change with taking the largest coin first. Two threes beat four and two ones.

    >>> best = [0]
    >>> for total in range(1,7):
    ...     best.append(1 + min(best[total-c] for c in (1,3,4) if c <= total))
    >>> best
    [0, 1, 2, 1, 1, 2, 2]

## 048 Counting paths

Count paths across a small grid with a blocked center. Remove the obstacle to recover six paths.

    >>> ways = [1,0,0]
    >>> for r in range(3):
    ...     for c in range(3):
    ...         ways[c] = 0 if (r,c)==(1,1) else ways[c] + (ways[c-1] if c else 0)
    >>> ways[-1]
    2

## 049 Single-use packing

Update capacities backwards so an item cannot be reused in the same round. Try ascending capacity instead.

    >>> values = [0]*5
    >>> for weight, value in [(2,5),(3,7)]:
    ...     for limit in range(4,weight-1,-1):
    ...         values[limit] = max(values[limit], values[limit-weight]+value)
    >>> values
    [0, 0, 5, 7, 7]

## 050 Meeting selection

Choose the earliest finishing compatible interval. Compare with choosing the earliest start.

    >>> end, chosen = 0, []
    >>> for a,b in sorted([(0,9),(1,3),(3,5),(4,7)], key=lambda x:x[1]):
    ...     if a >= end:
    ...         chosen.append((a,b))
    ...         end = b
    >>> chosen
    [(1, 3), (3, 5)]

## 051 Maximum contiguous gain

Discard a negative running prefix before extending a segment. Try all negative values to test initialization.

    >>> xs = [-4,3,-1,5,-9]
    >>> current = best = xs[0]
    >>> for x in xs[1:]:
    ...     current = max(x, current+x)
    ...     best = max(best,current)
    >>> best
    7
