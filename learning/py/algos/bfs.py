from ._graphs import order_check, random_adj, random_tree_adj

NAME = "bfs"
ARG_NAMES = ["adj", "start"]
EXPECTED = "n"
HINT = "use a FIFO queue and visit neighbors in list order."
BENCH_SIZES = [5000, 10000, 20000, 40000, 80000]

check = order_check(HINT)

FIXED_CASES = [
    ([[]], 0),
    ([[1], [2], []], 0),
    ([[1, 2], [3, 4], [5], [], [], []], 0),
    ([[1, 2], [3], [3], []], 0),
    ([[1], [2], [0]], 1),
    ([[1], [], [3], []], 0),
    ([[0, 1, 1], [0]], 0),
    ([[3, 1], [2], [], [1]], 0),
]


def random_case(rng):
    n = rng.randint(1, 15)
    return (random_adj(rng, n), rng.randrange(n))


def bench_case(rng, n):
    return (random_tree_adj(rng, n, extra=2 * n), 0)


# --- solution ---
from collections import deque


def bfs(adj, start):
    order = []
    seen = {start}
    queue = deque([start])
    while queue:
        u = queue.popleft()  # list.pop(0) would be O(n)
        order.append(u)
        for v in adj[u]:
            if v not in seen:
                seen.add(v)  # mark when enqueued, not when dequeued
                queue.append(v)
    return order
# --- end solution ---
