# Dynamic programming and greedy choices

Run each example from the root with `python -m lessons.workshop NNN`, replacing NNN with its number.

## 047 Minimum coins

Compare optimal change with taking the largest coin first. Two threes beat four and two ones.

    >>> best = [0]
    >>> for total in range(1,7):
    ...     best.append(1 + min(best[total-c] for c in (1,3,4) if c <= total))
    >>> best
    [0, 1, 2, 1, 1, 2, 2]

The table stores one minimum per subtotal. A unit coin makes every subtotal reachable. Largest-first commits too early and leaves a remainder of two.

    >>> remaining, greedy = 6, 0
    >>> for coin in (4, 3, 1):
    ...     used, remaining = divmod(remaining, coin)
    ...     greedy += used
    >>> greedy, best[6]
    (3, 2)

## 048 Counting paths

Count paths across a small grid with a blocked center. Remove the obstacle to recover six paths.

    >>> ways = [1,0,0]
    >>> for r in range(3):
    ...     for c in range(3):
    ...         ways[c] = 0 if (r,c)==(1,1) else ways[c] + (ways[c-1] if c else 0)
    >>> ways[-1]
    2

Each cell combines the previous row with the updated left neighbor. One row of storage loses the individual routes. With no obstacle, choose two of four moves to go down. Paths through the center have two choices on each side.

    >>> from math import comb
    >>> unrestricted = comb(4, 2)
    >>> unrestricted, unrestricted - comb(2, 1)**2 == ways[-1]
    (6, True)

## 049 Single-use packing

Update capacities backwards so an item cannot be reused in the same round. Try ascending capacity instead.

    >>> values = [0]*5
    >>> for weight, value in [(2,5),(3,7)]:
    ...     for limit in range(4,weight-1,-1):
    ...         values[limit] = max(values[limit], values[limit-weight]+value)
    >>> values
    [0, 0, 5, 7, 7]

A descending loop reads only prior-round entries. An ascending loop reads its own writes, so one item of weight two fills capacity four twice.

    >>> wrong = [0] * 5
    >>> for limit in range(2, 5):
    ...     wrong[limit] = max(wrong[limit], wrong[limit - 2] + 5)
    >>> wrong[4], values[4]
    (10, 7)

## 050 Meeting selection

Choose the earliest finishing compatible interval. Compare with choosing the earliest start.

    >>> end, chosen = 0, []
    >>> for a,b in sorted([(0,9),(1,3),(3,5),(4,7)], key=lambda x:x[1]):
    ...     if a >= end:
    ...         chosen.append((a,b))
    ...         end = b
    >>> chosen
    [(1, 3), (3, 5)]

Earliest finish leaves the largest remaining time window. The argument assumes equal meeting values and permits touching endpoints. Starting with the longest meeting blocks every alternative here.

    >>> first = (0, 9)
    >>> [slot for slot in [(1, 3), (3, 5), (4, 7)] if slot[0] >= first[1]]
    []

## 051 Maximum contiguous gain

Discard a negative running prefix before extending a segment. Try all negative values to test initialization.

    >>> xs = [-4,3,-1,5,-9]
    >>> current = best = xs[0]
    >>> for x in xs[1:]:
    ...     current = max(x, current+x)
    ...     best = max(best,current)
    >>> best
    7

The running value is the best nonempty segment ending at this position. Keeping only two totals saves space but loses the segment boundaries. Initializing the best to zero would silently admit an empty result.

    >>> losses = [-6, -2, -5]
    >>> current = best = losses[0]
    >>> for x in losses[1:]:
    ...     current = max(x, current + x)
    ...     best = max(best, current)
    >>> best
    -2
