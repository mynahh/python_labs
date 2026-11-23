import random

from src.lab07.search import (
    binary_search,
    linear_search,
    two_sum_brute,
    two_sum_fast,
)
from src.lab07.sorting import bubble_sort, insertion_sort, selection_sort


TRIALS = 100


def check_sorting(fn, trials=100) -> None:
    for trial in range(trials):
        if trial == 0:
            nums = []
        elif trial == 1:
            nums = [5]
        else:
            n = random.randint(0, 50)
            nums = [random.randint(-100, 100) for _ in range(n)]

        original = nums.copy()
        result = fn(nums)

        assert result == sorted(original), (
            f"{fn.__name__}: вход {original}, результат {result}"
        )
        assert nums == original, (
            f"{fn.__name__}: исходный список {original} изменился на {nums}"
        )
        assert result is not nums, (
            f"{fn.__name__}: функция вернула исходный список {original}"
        )


def check_search() -> None:
    for trial in range(TRIALS):
        n = 0 if trial == 0 else random.randint(1, 50)
        nums = [random.randint(-100, 100) for _ in range(n)]
        ordered = sorted(nums)

        # 101 гарантированно отсутствует. Крайние элементы проверяем явно.
        queries = [random.randint(-100, 100), 101]
        if ordered:
            queries.extend([ordered[0], ordered[-1]])

        for x in queries:
            try:
                expected = nums.index(x)
            except ValueError:
                expected = -1

            linear_index = linear_search(nums, x)
            binary_index = binary_search(ordered, x)

            assert linear_index == expected, (
                f"linear_search: список {nums}, x={x}, "
                f"получили {linear_index}, ожидали {expected}"
            )

            if expected == -1:
                assert binary_index == -1, (
                    f"binary_search: список {ordered}, x={x}, "
                    f"получили {binary_index}, ожидали -1"
                )
            else:
                assert (
                    0 <= binary_index < len(ordered)
                    and ordered[binary_index] == x
                ), f"binary_search: список {ordered}, x={x}, индекс {binary_index}"


def check_two_sum(trials=100) -> None:
    for trial in range(trials):
        n = random.randint(2, 50)
        nums = [random.randint(-100, 100) for _ in range(n)]

        if trial % 2 == 0:
            i, j = random.sample(range(n), 2)
            target = nums[i] + nums[j]
        else:
            target = 201  # Сумма двух чисел не может превысить 200.

        brute = two_sum_brute(nums, target)
        fast = two_sum_fast(nums, target)
        details = f"список {nums}, target={target}, brute={brute}, fast={fast}"

        if trial % 2 == 0:
            assert brute is not None and fast is not None, details
        else:
            assert brute is None and fast is None, details

        for pair in (brute, fast):
            if pair is not None:
                i, j = pair
                assert 0 <= i < j < len(nums), details
                assert nums[i] + nums[j] == target, details


def main():
    random.seed(42)
    sorts = (bubble_sort, insertion_sort, selection_sort)

    for fn in sorts:
        check_sorting(fn, trials=TRIALS)

    check_search()
    check_two_sum(trials=TRIALS)

    total = (len(sorts) + 2) * TRIALS
    print(f"OK: {total} проверок")


if __name__ == "__main__":
    main()