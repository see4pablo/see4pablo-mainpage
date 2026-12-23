NAME = "UnionFind"
ARG_NAMES = ["n", "ops"]
EXPECTED = "n"
BENCH_SIZES = [2000, 4000, 8000, 16000, 32000]
BENCH_COPY = False  # bench() builds its own UnionFind; ops are read-only

FIXED_CASES = [
    (1, [("connected", 0, 0)]),
    (2, [("connected", 0, 1), ("union", 0, 1), ("connected", 0, 1), ("union", 1, 0)]),
    (5, [("union", 0, 1), ("union", 2, 3), ("connected", 0, 3), ("union", 1, 3),
         ("connected", 0, 2), ("connected", 4, 0), ("union", 0, 3)]),
    (4, [("union", 0, 0), ("union", 3, 2), ("union", 2, 1), ("union", 1, 0), ("connected", 3, 0)]),
]


def random_case(rng):
    n = rng.randint(1, 12)
    ops = [(rng.choice(["union", "connected"]), rng.randrange(n), rng.randrange(n))
           for _ in range(rng.randint(1, 25))]
    return (n, ops)


def run(impl, args):
    """Results of every operation, then the final partition (as sorted groups)."""
    n, ops = args
    uf = impl(n)
    results = [getattr(uf, op)(a, b) for op, a, b in ops]
    groups = {}
    for x in range(n):
        groups.setdefault(uf.find(x), []).append(x)
    return results, sorted(groups.values())


def check(args, expected, got):
    (exp_res, exp_groups), (res, groups) = expected, got
    ops = args[1]
    for i, (e, g) in enumerate(zip(exp_res, res)):
        if e != g:
            op, a, b = ops[i]
            return False, f"Operation #{i} {op}({a}, {b}) should return {e}, got {g}."
    if exp_groups != groups:
        return False, "find() does not agree with the unions performed."
    return True, ""


def bench_case(rng, n):
    # a chain of unions, then repeated queries on its two ends:
    # without union by rank/size or path compression each query walks the chain
    return (n, [("union", i, i + 1) for i in range(n - 1)] + [("connected", 0, n - 1)] * n)


def bench(impl, args):
    n, ops = args
    uf = impl(n)
    for op, a, b in ops:
        getattr(uf, op)(a, b)


# --- solution ---
class UnionFind:
    def __init__(self, n):
        self.parent = list(range(n))
        self.size = [1] * n

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]  # path halving
            x = self.parent[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.size[ra] < self.size[rb]:  # attach the smaller tree under the bigger
            ra, rb = rb, ra
        self.parent[rb] = ra
        self.size[ra] += self.size[rb]
        return True

    def connected(self, a, b):
        return self.find(a) == self.find(b)
# --- end solution ---
