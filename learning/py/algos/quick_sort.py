from ._sorting import ARG_NAMES, FIXED_CASES, random_case, bench_case, check  # noqa: F401

NAME = "quick_sort"
EXPECTED = "n log n"
BENCH_SIZES = [2000, 4000, 8000, 16000, 32000]

# --- solution ---
import random


def quick_sort(arr):
    def partition(lo, hi):
        p = random.randint(lo, hi)  # random pivot avoids O(n²) on sorted input
        arr[p], arr[hi] = arr[hi], arr[p]
        pivot = arr[hi]
        i = lo
        for j in range(lo, hi):
            if arr[j] < pivot:
                arr[i], arr[j] = arr[j], arr[i]
                i += 1
        arr[i], arr[hi] = arr[hi], arr[i]
        return i

    def sort(lo, hi):
        while lo < hi:
            p = partition(lo, hi)
            # recurse into the smaller half, loop on the bigger one: O(log n) stack
            if p - lo < hi - p:
                sort(lo, p - 1)
                lo = p + 1
            else:
                sort(p + 1, hi)
                hi = p - 1

    sort(0, len(arr) - 1)
    return arr
# --- end solution ---
