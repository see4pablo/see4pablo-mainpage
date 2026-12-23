from ._sorting import ARG_NAMES, FIXED_CASES, random_case, bench_case, check  # noqa: F401

NAME = "insertion_sort"
EXPECTED = "n^2"
BENCH_SIZES = [250, 500, 1000, 2000]

# --- solution ---
def insertion_sort(arr):
    for i in range(1, len(arr)):
        key = arr[i]
        j = i - 1
        while j >= 0 and arr[j] > key:  # shift bigger elements right
            arr[j + 1] = arr[j]
            j -= 1
        arr[j + 1] = key
    return arr
# --- end solution ---
