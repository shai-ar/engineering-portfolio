# Graph scheduling and connectivity

Run each example from the root with `python -m lessons.workshop NNN`, replacing NNN with its number.

## 042 Build dependencies

A dependency must precede every consumer. Add another dependency to the final target and check the ordering.

    >>> from graphlib import TopologicalSorter
    >>> tuple(TopologicalSorter({'ship': ['test'], 'test': ['build']}).static_order())
    ('build', 'test', 'ship')

## 043 Detecting a cyclic plan

A back edge makes a build unschedulable. Inspect the cycle without relying on its starting vertex.

    >>> from graphlib import TopologicalSorter, CycleError
    >>> plan = TopologicalSorter({'a': ['b'], 'b': ['a']})
    >>> try:
    ...     plan.prepare()
    ... except CycleError as error:
    ...     print(sorted(set(error.args[1])))
    ['a', 'b']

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

## 045 Reachability with cycles

Track visited vertices to terminate even with a back edge. Add a disconnected vertex and observe the reachable set.

    >>> graph = {1: {2,3}, 2: {1}, 3: {4}, 4: set(), 5: set()}
    >>> seen, frontier = set(), {1}
    >>> while frontier:
    ...     seen.update(frontier)
    ...     frontier = set().union(*(graph[v] for v in frontier)) - seen
    >>> sorted(seen)
    [1, 2, 3, 4]

## 046 Reverse impact analysis

Invert a dependency map to find direct consumers of a failing component. Compare direct impact with transitive reachability.

    >>> dependencies = {'api': ['db','cache'], 'worker': ['db'], 'ui': ['api']}
    >>> sorted(k for k,v in dependencies.items() if 'db' in v)
    ['api', 'worker']
