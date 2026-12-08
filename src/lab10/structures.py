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
