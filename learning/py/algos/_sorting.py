"""Shared test data and checks for the sorting exercises."""

ARG_NAMES = ["arr"]

FIXED_CASES = [
    ([],),
    ([1],),
    ([2, 1],),
    ([1, 2, 3, 4, 5],),
    ([5, 4, 3, 2, 1],),
    ([3, 1, 2, 3, 1],),
    ([4, 4, 4, 4],),
    ([-2, 7, 0, -5, 3],),
    ([10, -1, 2**31, -(2**31), 0],),
]


def random_case(rng):
    return ([rng.randint(-50, 50) for _ in range(rng.randint(0, 40))],)


def bench_case(rng, n):
    return ([rng.randint(-10**6, 10**6) for _ in range(n)],)


def check(args, expected, got):
    if got is None:
        return False, "Returned None: return the sorted list (sorting in place is fine, then `return arr`)."
    if not isinstance(got, list):
        return False, f"Expected a list, got {type(got).__name__}."
    if got != expected:
        if sorted(got) != expected:
            return False, "Output is not a permutation of the input (elements lost or added)."
        bad = next(i for i in range(len(got) - 1) if got[i] > got[i + 1])
        return False, f"Not sorted: position {bad} holds {got[bad]} > {got[bad + 1]}."
    return True, ""
