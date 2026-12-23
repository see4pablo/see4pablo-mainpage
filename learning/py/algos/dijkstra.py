import math

from ._graphs import random_tree_adj

NAME = "dijkstra"
ARG_NAMES = ["n", "edges", "src"]
EXPECTED = "n log n"
BENCH_SIZES = [2000, 4000, 8000, 16000, 32000]

FIXED_CASES = [
    (1, [], 0),
    (3, [(0, 1, 4), (0, 2, 1), (2, 1, 2)], 0),
    (4, [(0, 1, 1), (1, 2, 1), (0, 2, 5), (2, 3, 1)], 0),
    (3, [(0, 1, 2)], 0),
    (3, [(0, 1, 0), (1, 2, 0)], 0),
    (2, [(0, 1, 5), (0, 1, 2)], 0),
    (3, [(1, 0, 1), (1, 2, 7), (0, 2, 1)], 1),
    (5, [(0, 1, 10), (0, 2, 1), (2, 3, 1), (3, 1, 1), (1, 4, 1)], 0),
    (3, [(1, 0, 1), (2, 1, 1)], 0),
]


def random_case(rng):
    n = rng.randint(1, 10)
    edges = [(rng.randrange(n), rng.randrange(n), rng.randint(0, 20))
             for _ in range(rng.randint(0, 20))]
    return (n, edges, rng.randrange(n))


def bench_case(rng, n):
    adj = random_tree_adj(rng, n, extra=3 * n)
    edges = [(u, v, rng.randint(1, 100)) for u in range(n) for v in adj[u]]
    return (n, edges, 0)


def check(args, expected, got):
    if not isinstance(got, (list, tuple)) or len(got) != len(expected):
        return False, f"Expected a list of {len(expected)} distances."
    for v, (e, g) in enumerate(zip(expected, got)):
        if e != g:
            hint = " (unreachable nodes must be math.inf)" if e == math.inf else ""
            return False, f"dist[{v}] should be {e}, got {g}{hint}."
    return True, ""


# --- solution ---
import heapq
import math


def dijkstra(n, edges, src):
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
    dist = [math.inf] * n
    dist[src] = 0
    heap = [(0, src)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:  # stale entry: u was already settled with a shorter distance
            continue
        for v, w in adj[u]:
            if d + w < dist[v]:
                dist[v] = d + w
                heapq.heappush(heap, (dist[v], v))
    return dist
# --- end solution ---
