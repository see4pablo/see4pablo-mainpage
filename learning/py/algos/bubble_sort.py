from ._sorting import ARG_NAMES, FIXED_CASES, random_case, bench_case, check  # noqa: F401

NAME = "bubble_sort"
EXPECTED = "n^2"
BENCH_SIZES = [250, 500, 1000, 2000]

# --- solution ---
def bubble_sort(arr):
    n = len(arr)
    for end in range(n - 1, 0, -1):
        swapped = False
        for i in range(end):
            if arr[i] > arr[i + 1]:
                arr[i], arr[i + 1] = arr[i + 1], arr[i]
                swapped = True
        if not swapped:  # already sorted: stop early
            break
    return arr
# --- end solution ---
