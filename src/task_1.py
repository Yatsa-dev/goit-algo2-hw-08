import random
from timeit import timeit
from lru import LRUCache
from tabulate import tabulate


def range_sum_no_cache(array: list[int], left: int, right: int) -> int:
    """Calculate the sum of a range without caching."""
    return sum(array[left:right + 1])


def update_no_cache(array: list[int], index: int, value: int):
    """Update the value at a specific index without caching."""
    array[index] = value


def range_sum_with_cache(array: list[int], left: int, right: int, cache: LRUCache) -> int:
    """Calculate the sum of a range with caching."""
    key = (left, right)
    cached_result = cache.get(key)
    if cached_result != -1:
        return cached_result

    result = sum(array[left:right + 1])
    cache.put(key, result)
    return result


def update_with_cache(array: list[int], index: int, value: int, cache: LRUCache):
    """Update the value at a specific index with caching."""
    cache.clear_cache_by_index(index)
    array[index] = value


def make_queries(n: int, q: int, hot_pool: int = 30, p_hot: float = 0.95, p_update: float = 0.03):
    """Generate a list of queries with a mix of 'Range' and 'Update' operations."""
    hot = [(random.randint(0, n // 2), random.randint(n // 2, n-1))
           for _ in range(hot_pool)]
    queries = []
    for _ in range(q):
        if random.random() < p_update:        # ~3% запитів — Update
            idx = random.randint(0, n-1)
            val = random.randint(1, 100)
            queries.append(("Update", idx, val))
        else:                                 # ~97% — Range
            if random.random() < p_hot:       # 95% — «гарячі» діапазони
                left, right = random.choice(hot)
            else:                             # 5% — випадкові діапазони
                left = random.randint(0, n-1)
                right = random.randint(left, n-1)
            queries.append(("Range", left, right))
    return queries


def test_no_cache(array: list[int], queries: list[tuple[str, int, int]]):
    """Test functions without caching."""
    for query in queries:
        match query:
            case ("Range", left, right):
                range_sum_no_cache(array, left, right)
            case ("Update", index, value):
                update_no_cache(array, index, value)


def test_with_cache(array: list[int], queries: list[tuple[str, int, int]], cache_size: int = 1000):
    """Test functions with LRU caching."""
    cache = LRUCache(cache_size)
    for query in queries:
        match query:
            case ("Range", left, right):
                range_sum_with_cache(array, left, right, cache)
            case ("Update", index, value):
                update_with_cache(array, index, value, cache)
    return cache.stat()


def test():
    array = [random.randint(1, 100) for _ in range(100_000)]
    queries = make_queries(100_000, 50_000)

    num_tests = 10
    report_data = []
    cache_stats = []

    time_no_cache = timeit(
        lambda: test_no_cache(array.copy(), queries), 
        number=num_tests)
    report_data.append(["No Cache", 0, time_no_cache / num_tests, 0])

    for cache_size in [10, 20, 30, 40, 50, 100, 500, 1000, 5000, 10_000]:
        cache_stats.append(test_with_cache(array.copy(), queries, cache_size))
        time_with_cache = timeit(
            lambda: test_with_cache(array.copy(), queries, cache_size),
            number=num_tests)
        report_data.append(["LRU Cache", cache_size, time_with_cache / num_tests, 
                           time_no_cache / time_with_cache])

    print("\nPerformance Report:")
    header = ["Cache Type", "Cache Size", "Time (seconds)", "Speedup"]
    print(tabulate(report_data, headers=header, floatfmt='0.4f', tablefmt="pipe"))

    print("\nCache Stats:")
    report_data = [[
        stat['capacity'],
        stat['max_size'],
        stat['get_hits'],
        stat['get_misses'],
        stat['put_hits'],
        stat['put_misses'],
        stat['clear_indexes'],
    ] for stat in cache_stats]
    header = ["Cache Size", "Max Size", "Get Hits", "Get Misses", "Put Hits", "Put Misses", "Cleared Indexes"]
    print(tabulate(report_data, headers=header, tablefmt="pipe"))


if __name__ == "__main__":
    test()