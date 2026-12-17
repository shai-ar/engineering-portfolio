# Graph scheduling and connectivity

Run each example from the root with `python -m lessons.workshop NNN`, replacing NNN with its number.

## 042 Build dependencies

A dependency must precede every consumer. Add another dependency to the final target and check the ordering.

    >>> import graphlib
    >>> from graphlib import TopologicalSorter
    >>> tuple(TopologicalSorter({'ship': ['test'], 'test': ['build']}).static_order())
    ('build', 'test', 'ship')

Topological sorting stores dependencies to avoid repeated scans. A cycle prevents a full order.

    >>> try:
    ...     _ = list(TopologicalSorter({'a':['a']}).static_order())
    ... except graphlib.CycleError:
    ...     print("rejected")
    rejected

## 043 Detecting a cyclic plan

A back edge makes a build unschedulable. Inspect the cycle without relying on its starting vertex.

    >>> from graphlib import TopologicalSorter, CycleError
    >>> plan = TopologicalSorter({'a': ['b'], 'b': ['a']})
    >>> try:
    ...     plan.prepare()
    ... except CycleError as error:
    ...     print(sorted(set(error.args[1])))
    ['a', 'b']

Cycle detection visits edges before dispatch. It adds startup work but avoids deadlock. A repaired dependency should now admit the prerequisite.

    >>> TopologicalSorter({'a':['b']}).static_order().__next__()
    'b'

## 044 Parallel build waves

Release two tasks together and check that one completion alone cannot unblock their join.

    >>> from graphlib import TopologicalSorter
    >>> plan = TopologicalSorter({'join': ['left', 'right']})
    >>> plan.prepare()
    >>> ready = plan.get_ready()
    >>> plan.done('left')
    >>> waiting = plan.get_ready()
    >>> plan.done('right')
    >>> ready, waiting, plan.get_ready()
    (('left', 'right'), (), ('join',))

An explicit completion barrier allows parallel work but depends on correct worker acknowledgments. Duplicate completion is illegal.

    >>> try:
    ...     _ = plan.done('left')
    ... except ValueError:
    ...     print("rejected")
    rejected

## 045 Reachability with cycles

Track visited vertices to terminate even with a back edge. Add a disconnected vertex and observe the reachable set.

    >>> graph = {1: {2,3}, 2: {1}, 3: {4}, 4: set(), 5: set()}
    >>> seen, frontier = set(), {1}
    >>> while frontier:
    ...     seen.update(frontier)
    ...     frontier = set().union(*(graph[v] for v in frontier)) - seen
    >>> sorted(seen)
    [1, 2, 3, 4]

A visited set costs one entry per reachable vertex. Without it, the edge back to 1 could restart the search. Vertex 5 exists but has no incoming path from 1.

    >>> set(graph) - seen
    {5}

## 046 Reverse impact analysis

Invert a dependency map to find direct consumers of a failing component. Compare direct impact with transitive reachability.

    >>> dependencies = {'api': ['db','cache'], 'worker': ['db'], 'ui': ['api']}
    >>> sorted(k for k,v in dependencies.items() if 'db' in v)
    ['api', 'worker']

A direct scan misses a second wave of failures. Repeating the scan finds the next layer. For many queries, index reverse edges once and track visited consumers.

    >>> direct = {k for k, v in dependencies.items() if 'db' in v}
    >>> sorted(k for k, v in dependencies.items() if direct.intersection(v))
    ['ui']
    >>> 'ui' in direct
    False
