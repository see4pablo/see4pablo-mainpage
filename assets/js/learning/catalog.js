/* Learning catalog: what to recall for each algorithm, and the starter code.
 * The tests, reference solution and benchmark live in learning/py/algos/<id>.py.
 * To add an algorithm: add an entry here and a matching Python module. */

window.LEARNING_CATALOG = [
  {
    id: "bubble_sort",
    category: "Sorting",
    title: "Bubble sort",
    time: "O(n²) · best O(n) with early exit",
    space: "O(1)",
    summary:
      "Repeatedly walk the list swapping adjacent pairs that are out of order. After pass k the k largest elements are in their final place at the end.",
    hints: [
      "Each pass can stop one position earlier than the previous one.",
      "If a pass makes no swaps the list is sorted: stop.",
      "Stable: equal elements are never swapped.",
    ],
    pseudocode: `for end from n-1 down to 1:
    swapped = false
    for i from 0 to end-1:
        if a[i] > a[i+1]:
            swap a[i], a[i+1]
            swapped = true
    if not swapped: break`,
    template: `def bubble_sort(arr: list[int]) -> list[int]:
    # sort in place (or not) and return the sorted list
    pass
`,
  },
  {
    id: "insertion_sort",
    category: "Sorting",
    title: "Insertion sort",
    time: "O(n²) · best O(n) on sorted input",
    space: "O(1)",
    summary:
      "Grow a sorted prefix: take the next element and shift larger elements of the prefix one slot right until its place opens up.",
    hints: [
      "Keep the element being inserted in a variable before shifting.",
      "Great for nearly sorted or tiny inputs; used inside hybrid sorts (Timsort).",
      "Stable when you only shift strictly greater elements.",
    ],
    pseudocode: `for i from 1 to n-1:
    key = a[i]
    j = i - 1
    while j >= 0 and a[j] > key:
        a[j+1] = a[j]
        j -= 1
    a[j+1] = key`,
    template: `def insertion_sort(arr: list[int]) -> list[int]:
    pass
`,
  },
  {
    id: "merge_sort",
    category: "Sorting",
    title: "Merge sort",
    time: "O(n log n) always",
    space: "O(n)",
    summary:
      "Divide and conquer: split in half, sort each half recursively, then merge the two sorted halves with two pointers.",
    hints: [
      "Base case: a list of length 0 or 1 is already sorted.",
      "Taking from the left on ties (<=) keeps it stable.",
      "Don't forget to append the leftovers of whichever half is not exhausted.",
    ],
    pseudocode: `merge_sort(a):
    if len(a) <= 1: return a
    left  = merge_sort(a[:mid])
    right = merge_sort(a[mid:])
    return merge(left, right)

merge(l, r):
    i = j = 0; out = []
    while i < len(l) and j < len(r):
        take the smaller of l[i], r[j]
    append the rest of l and r`,
    template: `def merge_sort(arr: list[int]) -> list[int]:
    pass
`,
  },
  {
    id: "quick_sort",
    category: "Sorting",
    title: "Quick sort",
    time: "O(n log n) average · O(n²) worst",
    space: "O(log n) stack",
    summary:
      "Pick a pivot, partition so smaller elements go left and larger go right, then sort both sides recursively. In place.",
    hints: [
      "A random pivot avoids the O(n²) worst case on sorted input.",
      "Lomuto partition: pivot at the end, index i marks the end of the 'smaller' zone.",
      "Not stable. Recurse into the smaller side first to bound the stack.",
    ],
    pseudocode: `quick_sort(a, lo, hi):
    if lo >= hi: return
    p = partition(a, lo, hi)
    quick_sort(a, lo, p-1)
    quick_sort(a, p+1, hi)

partition(a, lo, hi):          # Lomuto
    swap a[random(lo..hi)], a[hi]
    pivot = a[hi]; i = lo
    for j from lo to hi-1:
        if a[j] < pivot: swap a[i], a[j]; i += 1
    swap a[i], a[hi]
    return i`,
    template: `def quick_sort(arr: list[int]) -> list[int]:
    pass
`,
  },
  {
    id: "binary_search",
    category: "Searching",
    title: "Binary search",
    time: "O(log n)",
    space: "O(1)",
    summary:
      "On a sorted array, halve the search space each step by comparing the target with the middle element. Return the index of the leftmost occurrence of target, or -1.",
    hints: [
      "Use a half-open range [lo, hi) and loop while lo < hi.",
      "For the leftmost match keep going left even when arr[mid] == target.",
      "Check the final index is in range and actually equals the target.",
    ],
    pseudocode: `lo, hi = 0, n
while lo < hi:
    mid = (lo + hi) // 2
    if a[mid] < target: lo = mid + 1
    else:               hi = mid
return lo if lo < n and a[lo] == target else -1`,
    template: `def binary_search(arr: list[int], target: int) -> int:
    # index of the leftmost occurrence of target, or -1
    pass
`,
  },
  {
    id: "bfs",
    category: "Graphs",
    title: "Breadth-first search",
    time: "O(V + E)",
    space: "O(V)",
    summary:
      "Visit nodes level by level from the start using a FIFO queue. adj[u] lists u's out-neighbors; return the order nodes are visited, only those reachable from start.",
    hints: [
      "collections.deque: popleft() is O(1); list.pop(0) is O(n).",
      "Mark a node visited when you enqueue it, so it is never queued twice.",
      "Visit neighbors in the order they appear in adj[u].",
      "BFS gives shortest paths in unweighted graphs.",
    ],
    pseudocode: `seen = {start}; queue = [start]; order = []
while queue:
    u = queue.pop_front()
    order.append(u)
    for v in adj[u]:
        if v not in seen:
            seen.add(v); queue.push_back(v)
return order`,
    template: `def bfs(adj: list[list[int]], start: int) -> list[int]:
    pass
`,
  },
  {
    id: "dfs",
    category: "Graphs",
    title: "Depth-first search",
    time: "O(V + E)",
    space: "O(V)",
    summary:
      "Go as deep as possible before backtracking. Return the preorder of the recursive version: a node is recorded when first entered, neighbors explored in adj[u] order.",
    hints: [
      "Recursive is the simplest; Python's default recursion limit is ~1000.",
      "Iterative with a stack: push neighbors in reverse and skip already-visited nodes when popping.",
      "Basis of cycle detection, topological sort and connected components.",
    ],
    pseudocode: `visit(u):
    seen.add(u)
    order.append(u)
    for v in adj[u]:
        if v not in seen: visit(v)

visit(start); return order`,
    template: `def dfs(adj: list[list[int]], start: int) -> list[int]:
    pass
`,
  },
  {
    id: "dijkstra",
    category: "Graphs",
    title: "Dijkstra",
    time: "O((V + E) log V) with a binary heap",
    space: "O(V + E)",
    summary:
      "Shortest distances from src in a directed graph with non-negative weights. edges holds (u, v, w) tuples. Always settle the closest unsettled node, then relax its edges.",
    hints: [
      "heapq is a min-heap of (distance, node) tuples.",
      "Lazy deletion: when a popped distance is larger than dist[u], skip it.",
      "Unreachable nodes stay at math.inf.",
      "Negative weights break it: use Bellman-Ford instead.",
    ],
    pseudocode: `dist = [inf] * n; dist[src] = 0
heap = [(0, src)]
while heap:
    d, u = pop_min(heap)
    if d > dist[u]: continue        # stale
    for (v, w) in adj[u]:
        if d + w < dist[v]:
            dist[v] = d + w
            push(heap, (dist[v], v))
return dist`,
    template: `import heapq
import math


def dijkstra(n: int, edges: list[tuple[int, int, int]], src: int) -> list[float]:
    # dist[v] = shortest distance from src, math.inf if unreachable
    pass
`,
  },
  {
    id: "topological_sort",
    category: "Graphs",
    title: "Topological sort",
    time: "O(V + E)",
    space: "O(V + E)",
    summary:
      "Order the nodes of a directed graph so every edge u→v has u before v. Any valid order is accepted. If the graph has a cycle, return [].",
    hints: [
      "Kahn's algorithm: repeatedly take nodes with in-degree 0.",
      "If fewer than n nodes come out, the rest are on or behind a cycle.",
      "Alternative: DFS postorder, reversed (needs 3-color cycle detection).",
    ],
    pseudocode: `indegree[v] = number of edges into v
queue = all v with indegree 0
while queue:
    u = queue.pop_front(); order.append(u)
    for v in adj[u]:
        indegree[v] -= 1
        if indegree[v] == 0: queue.push_back(v)
return order if len(order) == n else []`,
    template: `def topo_sort(n: int, edges: list[tuple[int, int]]) -> list[int]:
    pass
`,
  },
  {
    id: "union_find",
    category: "Data structures",
    title: "Union-Find (DSU)",
    time: "≈ O(α(n)) per operation",
    space: "O(n)",
    summary:
      "Track a partition of 0..n-1 into disjoint sets. find(x) returns the set's representative, union(a, b) merges two sets (True if they were separate), connected(a, b) tells whether they share a set.",
    hints: [
      "parent[x] == x means x is a root.",
      "Union by size/rank keeps the trees shallow.",
      "Path compression (or halving) flattens the tree during find.",
      "A recursive find on a long chain hits the recursion limit.",
    ],
    pseudocode: `find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]   # path halving
        x = parent[x]
    return x

union(a, b):
    ra, rb = find(a), find(b)
    if ra == rb: return False
    attach the smaller tree's root under the bigger
    return True`,
    template: `class UnionFind:
    def __init__(self, n: int):
        pass

    def find(self, x: int) -> int:
        pass

    def union(self, a: int, b: int) -> bool:
        pass

    def connected(self, a: int, b: int) -> bool:
        pass
`,
  },
];

/* Python files loaded into the worker's virtual file system, relative to learning/py/. */
window.LEARNING_PY_FILES = [
  "harness.py",
  "algos/__init__.py",
  "algos/_sorting.py",
  "algos/_graphs.py",
  ...window.LEARNING_CATALOG.map((a) => `algos/${a.id}.py`),
];
