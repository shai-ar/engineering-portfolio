"""First-principles algorithms with explicit complexity bounds."""
from heapq import heappush, heappop
from itertools import count
from collections import OrderedDict
from math import isfinite

def shortest_paths(graph, source):
    """Dijkstra: O((V+E) log(E+1)) time, O(V+E) space."""
    for edges in graph.values():
        for _, w in edges:
            if not isfinite(w) or w < 0:
                raise ValueError("weights must be finite and nonnegative")
    dist = {source: 0}
    serial = count()
    heap = [(0, next(serial), source)]
    while heap:
        d, _, u = heappop(heap)
        if d != dist[u]:
            continue
        for v, w in graph.get(u, ()):
            nd = d + w
            if nd < dist.get(v, float("inf")):
                dist[v] = nd
                heappush(heap, (nd, next(serial), v))
    return dist

class Fenwick:
    """Point updates and prefix sums in O(log n), O(n) storage."""
    def __init__(self, n):
        if n < 1:
            raise ValueError("positive size required")
        self.n = n
        self.tree = [0] * (n + 1)
    def add(self, i, delta):
        if not 0 <= i < self.n:
            raise IndexError(i)
        i += 1
        while i <= self.n:
            self.tree[i] += delta
            i += i & -i
    def prefix(self, end):
        if not 0 <= end <= self.n:
            raise IndexError(end)
        total = 0
        while end:
            total += self.tree[end]
            end -= end & -end
        return total

class LRU:
    """Bounded single-threaded cache; expected O(1) operations."""
    def __init__(self, capacity):
        if capacity < 1:
            raise ValueError("positive capacity required")
        self.capacity = capacity
        self.data = OrderedDict()
    def get(self, key):
        value = self.data[key]
        self.data.move_to_end(key)
        return value
    def put(self, key, value):
        self.data[key] = value
        self.data.move_to_end(key)
        if len(self.data) > self.capacity:
            self.data.popitem(last=False)
