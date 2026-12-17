# Complexity of the algorithms

| Function | Time | Space | Reason |
|---|---|---|---|
| binary_search | O(log n) | O(1) | Each step halves the search range; only a few index variables are kept. |
| merge_sort | O(n log n) | O(n) | log n levels of splitting, each level merges n items; merging needs extra lists. |
| find_duplicates | O(n) to find, plus O(d log d) to order the d duplicates | O(n) | One pass with set look-ups (O(1) each); the set stores up to n ids; final A-Z ordering costs d log d. |
| top_k_heaviest | O(n log k) | O(k) | heapq.nsmallest keeps a heap of only k items while scanning n parcels. |
| shortest_route | O((V + E) log V) | O(V + E) | Heap-based Dijkstra may add duplicate entries as distances improve, so the lazy priority queue can hold O(E) entries; distances, predecessors and visited towns use O(V). |

`bench.py` times 500 identical lookups per sample at each listed size, reports the
median of three samples, and uses a fixed random seed for repeatability. Targets
include both hits and misses; the set is built before timing, so the measurements
compare lookup cost rather than set-construction cost.
