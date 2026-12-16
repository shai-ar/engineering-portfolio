# Searching ordered data

Run each example from the root with `python -m lessons.workshop NNN`, replacing NNN with its number.

## 037 Insertion boundaries

Find the half-open interval containing every duplicate. Try a missing value and compare both boundaries.

    >>> from bisect import bisect_left, bisect_right
    >>> xs = [1, 3, 3, 3, 8]
    >>> bisect_left(xs, 3), bisect_right(xs, 3)
    (1, 4)

Two logarithmic searches avoid a scan. Sorted input is essential and an empty interval means absence.

    >>> bisect_left(xs, 4) < bisect_right(xs, 4)
    False


## 038 Merging sorted streams

Merge two time-ordered partitions without sorting their concatenation. Try an unsorted input to see the precondition.

    >>> from heapq import merge
    >>> list(merge([1, 6, 9], [2, 4, 6]))
    [1, 2, 4, 6, 6, 9]

The heap buffers one head per source, trading lower memory for a sorted-input contract. An out-of-order source breaks that contract.

    >>> list(merge([9,1],[3])) == [1,3,9]
    False


## 039 Selecting a small leaderboard

Keep only two candidates by score. Ties preserve input order here. Reverse the tied records to observe the effect.

    >>> from heapq import nlargest
    >>> nlargest(2, [('a', 5), ('b', 8), ('c', 5)], key=lambda row: row[1])
    [('b', 8), ('a', 5)]

The bounded heap saves memory for small cutoffs. A zero budget excludes every candidate and ties need an explicit policy.

    >>> nlargest(0,[4,5])
    []


## 040 Adjacent runs

Compress consecutive statuses. The second healthy period must remain distinct from the first.

    >>> from itertools import groupby
    >>> [(state, len(list(run))) for state, run in groupby('UUDDU')]
    [('U', 2), ('D', 2), ('U', 1)]

The iterator keeps only the active run. It cannot combine separated visits to the same state.

    >>> len(list(groupby('UDU'))) == 2
    False


## 041 Gaps in sequence numbers

Locate missing inclusive ranges without expanding every number. Try a million-element gap.

    >>> from itertools import pairwise
    >>> [(a+1, b-1) for a,b in pairwise([1, 2, 5, 9]) if b > a+1]
    [(3, 4), (6, 8)]

Pairwise inspection needs constant working space but assumes ordered IDs. A duplicate must never open a gap.

    >>> [(a,b) for a,b in pairwise([1,1,2]) if b>a+1]
    []
