# Al-assisted (Copilot), checked by me
"""Compare membership searches across increasing list sizes."""
import random
import statistics
import time

from algorithms import binary_search

LOOKUPS = 500
REPEATS = 3


def median_time(search, targets):
    search(targets[0])
    samples = []
    expected_hits = None
    for _ in range(REPEATS):
        hits = 0
        start = time.perf_counter()
        for target in targets:
            hits += search(target)
        samples.append(time.perf_counter() - start)
        if expected_hits is None:
            expected_hits = hits
        elif hits != expected_hits:
            raise RuntimeError("Search results changed between samples")
    return statistics.median(samples), expected_hits


def main():
    print("Median of 3 samples; 500 lookups per sample (about half hits).")
    print(f"{'n':>10} {'x in list (s)':>15} {'binary_search (s)':>19} {'x in set (s)':>14}")
    rng = random.Random(0)
    for n in (1_000, 10_000, 100_000, 1_000_000):
        data = list(range(n))            # already sorted
        as_set = set(data)
        targets = [rng.randrange(2 * n) for _ in range(LOOKUPS)]
        t_list, list_hits = median_time(lambda x: x in data, targets)
        t_bin, bin_hits = median_time(lambda x: binary_search(data, x) >= 0, targets)
        t_set, set_hits = median_time(lambda x: x in as_set, targets)
        if list_hits != bin_hits or list_hits != set_hits:
            raise RuntimeError("Search methods returned inconsistent results")

        print(f"{n:>10} {t_list:>15.6f} {t_bin:>19.6f} {t_set:>14.6f}")


if __name__ == "__main__":
    main()
