"""Сравнение времени серий операций и выгрузка измерений в CSV."""

from pathlib import Path
from statistics import median
from timeit import repeat

from src.lab04.io_txt_csv import write_csv
from src.lab10.linked_list import ll_prepend


SIZES = (10_000, 100_000)
REPEATS = 5
OUTPUT = Path(__file__).resolve().parents[2] / "data" / "lab10" / "bench.csv"
HEADER = ("operation", "n", "list_s", "alternative", "alternative_s", "speedup")


def measure(statement: str, setup: str, n: int) -> float:
    """Возвращает медиану времени пяти серий по n операций."""
    times = repeat(
        stmt=statement,
        setup=setup,
        globals={"n": n, "ll_prepend": ll_prepend},
        repeat=REPEATS,
        number=n,
    )
    return median(times)


def bench_queue(n: int) -> tuple[float, float]:
    list_time = measure("items.pop(0)", "items = list(range(n))", n)
    deque_time = measure(
        "items.popleft()", "from collections import deque\nitems = deque(range(n))", n
    )
    return list_time, deque_time


def bench_prepend(n: int) -> tuple[float, float]:
    list_time = measure("items.insert(0, 0)", "items = []", n)
    linked_time = measure("head = ll_prepend(head, 0)", "head = None", n)
    return list_time, linked_time


def main() -> None:
    rows = []
    print(f"{'operation':<12} {'n':>8} {'list, s':>11} {'alternative':>12} "
          f"{'alt., s':>11} {'list / alt.':>12}")
    for operation, alternative, bench in (
        ("dequeue", "deque", bench_queue),
        ("prepend", "linked list", bench_prepend),
    ):
        for n in SIZES:
            list_time, alt_time = bench(n)
            speedup = list_time / alt_time
            rows.append((operation, n, f"{list_time:.9f}", alternative,
                         f"{alt_time:.9f}", f"{speedup:.3f}"))
            print(f"{operation:<12} {n:>8} {list_time:>11.6f} {alternative:>12} "
                  f"{alt_time:>11.6f} {speedup:>11.2f}x")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    write_csv(rows=rows, path=OUTPUT, header=HEADER)


if __name__ == "__main__":
    main()
