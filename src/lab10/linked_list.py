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
