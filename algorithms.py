# AI-assisted (Claude), checked by me
"""Core algorithms for Vaigai Parcel Service (standard library only)."""
import heapq


def binary_search(sorted_items, target):
    """Return the index of target in an ascending list, or -1 if it is absent."""
    low, high = 0, len(sorted_items) - 1
    while low <= high:
        mid = (low + high) // 2
        if sorted_items[mid] == target:
            return mid
        if sorted_items[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1


def merge_sort(items, key=None):
    """Return a new list in ascending order of key(item); equal keys keep their order."""
    if key is None:
        key = lambda x: x
    data = list(items)  # copy, so the input is never changed
    if len(data) <= 1:
        return data
    mid = len(data) // 2
    left = merge_sort(data[:mid], key)
    right = merge_sort(data[mid:], key)
    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        # take from the right only if strictly smaller -> stability
        if key(right[j]) < key(left[i]):
            merged.append(right[j])
            j += 1
        else:
            merged.append(left[i])
            i += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def find_duplicates(ids):
    """Return ids that appear more than once, each once, in A-Z order."""
    seen = set()
    repeated = set()
    for item in ids:
        if item in seen:
            repeated.add(item)
        else:
            seen.add(item)
    return sorted(repeated)


def top_k_heaviest(parcels, k):
    """Return the ids of the k heaviest (id, weight) pairs; ties -> smaller id first."""
    if k <= 0:
        return []
    best = heapq.nsmallest(k, parcels, key=lambda p: (-p[1], p[0]))
    return [parcel_id for parcel_id, _ in best]


def build_graph(rows):
    """Turn (town_a, town_b, km) rows into {town: {neighbour: km}} (two-way roads)."""
    graph = {}
    for a, b, km in rows:
        graph.setdefault(a, {})[b] = km
        graph.setdefault(b, {})[a] = km
    return graph


def shortest_route(graph, start, end):
    """Dijkstra with a heap: return (total_km, [towns]); (None, []) if no route."""
    for town in (start, end):
        if town not in graph:
            raise ValueError(f"Unknown town: {town}")
    if start == end:
        return (0, [start])
    dist = {start: 0}
    previous = {}
    heap = [(0, start)]
    done = set()
    while heap:
        d, town = heapq.heappop(heap)
        if town in done:
            continue
        done.add(town)
        if town == end:
            break
        for neighbour, km in graph[town].items():
            new_d = d + km
            if neighbour not in dist or new_d < dist[neighbour]:
                dist[neighbour] = new_d
                previous[neighbour] = town
                heapq.heappush(heap, (new_d, neighbour))
    if end not in done:
        return (None, [])
    path = [end]
    while path[-1] != start:
        path.append(previous[path[-1]])
    path.reverse()
    return (dist[end], path)
