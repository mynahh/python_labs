import csv
import random
import signal
import timeit
from pathlib import Path

from src.lab04.io_txt_csv import write_csv
from src.lab07.search import (
    binary_search,
    linear_search,
    two_sum_brute,
    two_sum_fast,
)
from src.lab07.sorting import bubble_sort, insertion_sort, selection_sort


HEADER = ("task", "n", "impl", "seconds")
SORTS = (sorted, bubble_sort, insertion_sort, selection_sort)


def measure(fn, limit=None):
    if limit is None:
        return timeit.timeit(fn, number=1)

    def on_timeout(signum, frame):
        raise TimeoutError

    previous_handler = signal.signal(signal.SIGALRM, on_timeout)
    try:
        signal.alarm(limit)
        return timeit.timeit(fn, number=1)
    except TimeoutError:
        return f"> {limit} с"
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, previous_handler)


def read_sort_data(n):
    path = Path(f"data/samples/lab07/numbers_{n}.csv")

    if path.is_file():
        with path.open(encoding="utf-8", newline="") as file:
            return [int(row["value"]) for row in csv.DictReader(file)]

    return [random.randint(-1_000_000, 1_000_000) for _ in range(n)]


def bench_sorts(n):
    data = read_sort_data(n)
    rows = []

    for fn in SORTS:
        limit = 60 if n == 100_000 and fn is not sorted else None
        seconds = measure(lambda: fn(data), limit)
        rows.append(("sort", n, fn.__name__, seconds))

    return rows


def run_queries(fn, data, queries):
    for x in queries:
        fn(data, x)


def bench_search():
    n = 100_000
    data = [random.randint(0, 2 * n) for _ in range(n)]
    queries = [random.randint(0, 2 * n) for _ in range(10_000)]

    def prepare_binary_data():
        nonlocal ordered
        ordered = sorted(data)

    ordered = []
    sort_seconds = measure(prepare_binary_data)
    linear_seconds = measure(lambda: run_queries(linear_search, data, queries))
    binary_seconds = measure(lambda: run_queries(binary_search, ordered, queries))

    return [
        ("search", n, "linear_search", linear_seconds),
        ("search", n, "binary_preparation", sort_seconds),
        ("search", n, "binary_search", binary_seconds),
    ]


def bench_two_sum(n):
    data = random.sample(range(-10_000_000, 10_000_000), n)
    i, j = random.sample(range(n), 2)
    target = data[i] + data[j]
    rows = []

    for fn in (two_sum_brute, two_sum_fast):
        seconds = measure(lambda: fn(data, target))
        rows.append(("two_sum", n, fn.__name__, seconds))

    return rows


def main():
    random.seed(42)
    rows = []

    for n in (1_000, 10_000, 100_000):
        rows.extend(bench_sorts(n))

    rows.extend(bench_search())

    for n in (1_000, 10_000):
        rows.extend(bench_two_sum(n))

    print(f"{'task':<10} {'n':>8} {'impl':<22} {'seconds':>12}")

    for task, n, impl, seconds in rows:
        display = f"{seconds:.6f}" if isinstance(seconds, float) else seconds
        print(f"{task:<10} {n:>8} {impl:<22} {display:>12}")

    path = Path("data/lab07/bench.csv")
    path.parent.mkdir(parents=True, exist_ok=True)
    write_csv(rows, path, header=HEADER)
    print(f"\nТаблица сохранена в {path}")


if __name__ == "__main__":
    main()