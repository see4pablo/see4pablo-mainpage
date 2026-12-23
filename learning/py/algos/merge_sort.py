from ._sorting import ARG_NAMES, FIXED_CASES, random_case, bench_case, check  # noqa: F401

NAME = "merge_sort"
EXPECTED = "n log n"
BENCH_SIZES = [2000, 4000, 8000, 16000, 32000]

# --- solution ---
def merge_sort(arr):
    if len(arr) <= 1:
        return arr
    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:  # <= keeps the sort stable
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged
# --- end solution ---
