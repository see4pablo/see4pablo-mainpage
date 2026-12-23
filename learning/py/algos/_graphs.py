"""Random graph generators shared by the graph exercises."""


def random_adj(rng, n, max_out=3):
    return [[rng.randrange(n) for _ in range(rng.randint(0, max_out))] for _ in range(n)]


def random_tree_adj(rng, n, extra=0):
    """Directed random recursive tree rooted at 0 (shallow), plus `extra` random edges."""
    adj = [[] for _ in range(n)]
    for v in range(1, n):
        adj[rng.randrange(v)].append(v)
    for _ in range(extra):
        adj[rng.randrange(n)].append(rng.randrange(n))
    return adj


def order_check(hint):
    def check(args, expected, got):
        if got == expected:
            return True, ""
        if not isinstance(got, list):
            return False, f"Expected a list, got {type(got).__name__}."
        if sorted(got) == sorted(expected):
            return False, f"Right nodes, wrong order: {hint}"
        if len(set(got)) != len(got):
            return False, "Some node appears twice: mark nodes as visited."
        return False, "Must visit exactly the nodes reachable from start."
    return check
