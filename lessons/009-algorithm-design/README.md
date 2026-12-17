# P009 · Algorithm design

[Engineering lessons](../README.md) · [Workshop catalog](../013-engineering-workshop/README.md)

## Why revisit an expensive route?

A router sees a direct link to a destination before discovering a lower-cost relay. Predict which route wins and how a disconnected node appears. Run `python -m lessons P009` from the portfolio root.

```pycon
>>> from lab.algorithms import shortest_paths
>>> graph = {"edge": [("db", 9), ("relay", 2)], "relay": [("db", 1)], "archive": []}
>>> distances = shortest_paths(graph, "edge")
>>> distances["db"], "archive" in distances
(3, False)
>>> shortest_paths({"edge": [("db", -1)]}, "edge")
Traceback (most recent call last):
...
ValueError: weights must be finite and nonnegative
```

A tentative distance can improve before the cheapest queued route is settled. The heap spends memory to avoid scanning every node at each step. Negative weights violate the ordering assumption. Try exercise 024 for equal priorities and zero-cost cycles.

## Experiments and verification

Run `PYTHONPATH=tests python -m unittest -v test_algorithm_lessons.Algorithms.test_routing`
from the repository root. Substitute any method below for the last component.
Run the batch with `python -m unittest discover -s tests -p test_algorithm_lessons.py -v`.
Inspect [the implementation](../../lab/algorithms.py) alongside the reference checks.

| Method | Predict before running | Explanation and variation |
|---|---|---|
| test_routing | Does the first discovered route to b win? | Relaxation lowers cost from 9 to 3. Add a direct cost of 1 and d falls from 6 to 4. Try an unreachable destination. |
| test_tied_priorities | Can zero-cost cycles keep growing the heap? | Strict improvement terminates the cycle. A serial number breaks ties between incomparable node labels. Reverse the adjacency order. |
| test_ranges | Which intervals change after a correction at index 2? | Subtract two exclusive prefixes in logarithmic time. The exhaustive oracle checks empty ranges and both boundaries. Move the correction to the final slot. |
| test_cache_pressure | What is the minimum capacity that avoids repeated misses? | Three slots match the working set. Two evict every next request. Compare with a grouped access trace. |
