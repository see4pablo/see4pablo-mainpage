NAME = "topo_sort"
ARG_NAMES = ["n", "edges"]
EXPECTED = "n"
BENCH_SIZES = [5000, 10000, 20000, 40000, 80000]

FIXED_CASES = [
    (1, []),
    (3, [(0, 1), (1, 2)]),
    (3, [(2, 1), (1, 0)]),
    (4, [(0, 1), (0, 2), (1, 3), (2, 3)]),
    (5, []),
    (3, [(0, 1), (1, 2), (2, 0)]),
    (2, [(0, 0)]),
    (4, [(0, 1), (2, 3), (3, 2)]),
    (6, [(5, 2), (5, 0), (4, 0), (4, 1), (2, 3), (3, 1)]),
]


def _dag(rng, n, m):
    perm = list(range(n))
    rng.shuffle(perm)
    edges = []
    for _ in range(m):
        a, b = sorted(rng.sample(range(n), 2))
        edges.append((perm[a], perm[b]))
    return edges


def random_case(rng):
    n = rng.randint(1, 10)
    edges = _dag(rng, n, rng.randint(0, 15)) if n > 1 else []
    if rng.random() < 0.3:  # maybe close a cycle
        edges.append((rng.randrange(n), rng.randrange(n)))
    return (n, edges)


def bench_case(rng, n):
    return (n, _dag(rng, n, 3 * n))


def check(args, expected, got):
    n, edges = args
    if not isinstance(got, (list, tuple)):
        return False, f"Expected a list, got {type(got).__name__}."
    if expected == []:
        return (list(got) == [], "" if list(got) == [] else "The graph has a cycle: return [].")
    if sorted(got) != list(range(n)):
        return False, f"Must contain every node 0..{n - 1} exactly once."
    pos = {v: i for i, v in enumerate(got)}
    for u, v in edges:
        if pos[u] > pos[v]:
            return False, f"Edge {u}→{v} violated: {v} appears before {u}."
    return True, ""


# --- solution ---
from collections import deque


def topo_sort(n, edges):
    adj = [[] for _ in range(n)]
    indegree = [0] * n
    for u, v in edges:
        adj[u].append(v)
        indegree[v] += 1
    queue = deque(v for v in range(n) if indegree[v] == 0)
    order = []
    while queue:
        u = queue.popleft()
        order.append(u)
        for v in adj[u]:
            indegree[v] -= 1
            if indegree[v] == 0:
                queue.append(v)
    return order if len(order) == n else []  # leftovers mean a cycle
# --- end solution ---
