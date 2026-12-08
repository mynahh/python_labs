# Лабораторная работа № 10. Структуры данных
### Стек, очередь и скобки

| Функция | Что делает | |
| --- | --- | --- |
| `stack_push(st, item)` | Добавляет элемент на вершину. 
| `stack_pop(st)` | Снимает элемент с вершины. Для пустого стека выбрасывает `IndexError`. 
| `stack_peek(st)` | Читает вершину. Для пустого стека возвращает `None`. 
| `stack_is_empty(st)` | Проверяет пустоту стека. 
| `queue_enqueue(q, item)` | Добавляет элемент справа. 
| `queue_dequeue(q)` | Извлекает элемент слева. Для пустой очереди выбрасывает `IndexError`. 
| `queue_peek(q)` | Читает первый элемент. Для пустой очереди возвращает `None`. 
| `queue_is_empty(q)` | Проверяет пустоту очереди. 
| `is_balanced(s)` | Кладёт открывающие скобки в стек, сверяет закрывающие с вершиной, игнорирует остальные символы. После прохода стек должен быть пуст. 

### Односвязный список

| Функция | Что делает ||
| --- | --- | --- |
| `ll_from_list(values)` | Собирает список справа налево вставками в голову, сохраняя исходный порядок. 
| `ll_to_list(head)` | Собирает значения узлов в обычный список. 
| `ll_length(head)` | Считает узлы проходом от головы. 
| `ll_prepend(head, value)` | Создаёт новую голову со ссылкой на прежнюю. 
| `ll_append(head, value)` | Доходит до хвоста и прицепляет новый узел. Для пустого списка возвращает новый узел. 
| `ll_insert(head, idx, value)` | Вставляет по индексу от 0 до длины включительно. Для остальных индексов выбрасывает `IndexError`. | O(1) в голову, O(n) в худшем случае |
| `ll_remove(head, value)` | Удаляет первое совпадение. Если значения нет, выбрасывает `ValueError`.  
| `ll_reverse(head)` | Меняет ссылки на месте и возвращает голову развёрнутого списка. 
| `ll_repr(head)` | Возвращает цепочку вида `[1] -> [2] -> None`. Для пустого списка возвращает строку `"None"`. 

## Код
### structures.py
```python
"""Стек, очередь и проверка скобок."""

from collections import deque
from typing import Any


def stack_push(st: list, item: Any) -> None:
    st.append(item)


def stack_pop(st: list) -> Any:
    if stack_is_empty(st):
        raise IndexError("Нельзя снять элемент с пустого стека")
    return st.pop()


def stack_peek(st: list) -> Any | None:
    return st[-1] if st else None


def stack_is_empty(st: list) -> bool:
    return not st


def queue_enqueue(q: deque, item: Any) -> None:
    q.append(item)


def queue_dequeue(q: deque) -> Any:
    if queue_is_empty(q):
        raise IndexError("Нельзя снять элемент из пустой очереди")
    return q.popleft()


def queue_peek(q: deque) -> Any | None:
    return q[0] if q else None


def queue_is_empty(q: deque) -> bool:
    return not q


def is_balanced(s: str) -> bool:
    """Проверяет порядок и вложенность скобок за один проход."""
    opening = "([{"
    pairs = {")": "(", "]": "[", "}": "{"}
    st = []

    for char in s:
        if char in opening:
            stack_push(st, char)
        elif char in pairs:
            if stack_is_empty(st) or stack_pop(st) != pairs[char]:
                return False

    return stack_is_empty(st)

```
### bench.py
```python
"""Функции над односвязным списком."""

from __future__ import annotations

from typing import Any


class Node:
    def __init__(self, value: Any, next: Node | None = None):
        self.value = value
        self.next = next


def ll_from_list(values: list) -> Node | None:
    head = None
    for value in reversed(values):
        head = ll_prepend(head, value)
    return head


def ll_to_list(head: Node | None) -> list:
    values = []
    cur = head
    while cur is not None:
        values.append(cur.value)
        cur = cur.next
    return values


def ll_length(head: Node | None) -> int:
    length = 0
    cur = head
    while cur is not None:
        length += 1
        cur = cur.next
    return length


def ll_prepend(head: Node | None, value: Any) -> Node:
    return Node(value, head)


def ll_append(head: Node | None, value: Any) -> Node:
    if head is None:
        return Node(value)

    tail = head
    while tail.next is not None:
        tail = tail.next
    tail.next = Node(value)
    return head


def ll_insert(head: Node | None, idx: int, value: Any) -> Node:
    if idx < 0:
        raise IndexError("Индекс вставки вне диапазона")
    if idx == 0:
        return ll_prepend(head, value)

    prev = head
    for _ in range(idx - 1):
        if prev is None:
            raise IndexError("Индекс вставки вне диапазона")
        prev = prev.next
    if prev is None:
        raise IndexError("Индекс вставки вне диапазона")

    prev.next = Node(value, prev.next)
    return head


def ll_remove(head: Node | None, value: Any) -> Node | None:
    """Удаляет первое вхождение или выбрасывает ValueError."""
    prev = None
    cur = head
    while cur is not None:
        if cur.value == value:
            if prev is None:
                return cur.next
            prev.next = cur.next
            return head
        prev, cur = cur, cur.next

    raise ValueError(f"В односвязном списке нет значения {value!r}")


def ll_reverse(head: Node | None) -> Node | None:
    prev = None
    cur = head
    while cur is not None:
        nxt = cur.next
        cur.next = prev
        prev = cur
        cur = nxt
    return prev


def ll_repr(head: Node | None) -> str:
    parts = []
    cur = head
    while cur is not None:
        parts.append(f"[{cur.value}]")
        cur = cur.next
    parts.append("None")
    return " -> ".join(parts)

```
### linked_list.py
```python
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

```



