NAME = "binary_search"
ARG_NAMES = ["arr", "target"]
EXPECTED = "log n"
BENCH_SIZES = [1000, 10000, 100000, 1000000]
BENCH_COPY = False  # read-only input: no need to copy a million-element list

FIXED_CASES = [
    ([], 5),
    ([5], 5),
    ([5], 3),
    ([1, 3, 5, 7], 1),
    ([1, 3, 5, 7], 7),
    ([1, 3, 5, 7], 4),
    ([1, 3, 5, 7], 0),
    ([1, 3, 5, 7], 8),
    ([1, 2, 2, 2, 3], 2),
    ([2, 2, 2, 2], 2),
    ([-5, -1, 0, 3], -1),
]

def random_case(rng):
    arr = sorted(rng.randint(0, 20) for _ in range(rng.randint(0, 30)))
    return (arr, rng.randint(-1, 21))

def bench_case(rng, n):
    return (list(range(0, 2 * n, 2)), [rng.randrange(2 * n) for _ in range(300)])


def check(args, expected, got):
    if got == expected:
        return True, ""
    arr, target = args
    if isinstance(got, int) and 0 <= got < len(arr) and arr[got] == target:
        return False, f"Found the target, but not its leftmost occurrence (index {expected})."
    return False, ""

def bench(impl, args):
    arr, targets = args
    for t in targets:
        impl(arr, t)

# --- solution ---
def binary_search(arr, target):
    lo, hi = 0, len(arr)  # search space is [lo, hi)
    while lo < hi:
        mid = (lo + hi) // 2
        if arr[mid] < target:
            lo = mid + 1
        else:
            hi = mid  # arr[mid] >= target: answer is mid or to its left
    return lo if lo < len(arr) and arr[lo] == target else -1
# --- end solution ---
