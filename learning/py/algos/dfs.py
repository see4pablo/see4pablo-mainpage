from ._graphs import order_check, random_adj, random_tree_adj

NAME = "dfs"
ARG_NAMES = ["adj", "start"]
EXPECTED = "n"
HINT = ("recursive preorder, neighbors in list order (iterative? push neighbors in reverse "
        "and mark them when popped).")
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
    # a tree keeps recursion depth logarithmic, so recursive solutions are fine
    return (random_tree_adj(rng, n), 0)


# --- solution ---
def dfs(adj, start):
    order = []
    seen = set()

    def visit(u):
        seen.add(u)
        order.append(u)  # preorder: record on entry
        for v in adj[u]:
            if v not in seen:
                visit(v)

    visit(start)
    return order
# --- end solution ---
