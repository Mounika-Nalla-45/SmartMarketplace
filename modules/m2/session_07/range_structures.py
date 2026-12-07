"""Fenwick and lazy segment trees; all ranges are half-open [left, right)."""
from collections.abc import Sequence


class FenwickTree:
    """Point updates and prefix/range sums in O(log n)."""
    def __init__(self, values: Sequence[int]) -> None:
        self.n = len(values)
        self.tree = [0] * (self.n + 1)
        for index, value in enumerate(values, 1):
            self.tree[index] += value
            parent = index + (index & -index)
            if parent <= self.n:
                self.tree[parent] += self.tree[index]

    def add(self, index: int, delta: int) -> None:
        if not 0 <= index < self.n:
            raise IndexError("Index outside Fenwick Tree")
        position = index + 1
        while position <= self.n:
            self.tree[position] += delta
            position += position & -position

    def prefix_sum(self, end: int) -> int:
        if not 0 <= end <= self.n:
            raise IndexError("Prefix boundary outside Fenwick Tree")
        total, position = 0, end
        while position:
            total += self.tree[position]
            position -= position & -position
        return total

    def range_sum(self, left: int, right: int) -> int:
        if not 0 <= left <= right <= self.n:
            raise IndexError("Invalid range")
        return self.prefix_sum(right) - self.prefix_sum(left)


class LazySegmentTree:
    """Range addition and range sum with lazy propagation, O(log n) per op."""
    def __init__(self, values: Sequence[int]) -> None:
        self.n = len(values)
        size = max(1, 4 * self.n)
        self.tree = [0] * size
        self.lazy = [0] * size
        if self.n:
            self._build(1, 0, self.n, values)

    def _build(self, node: int, start: int, end: int, values: Sequence[int]) -> None:
        if end - start == 1:
            self.tree[node] = values[start]
            return
        middle = (start + end) // 2
        self._build(node * 2, start, middle, values)
        self._build(node * 2 + 1, middle, end, values)
        self.tree[node] = self.tree[node * 2] + self.tree[node * 2 + 1]

    def _apply(self, node: int, start: int, end: int, delta: int) -> None:
        self.tree[node] += (end - start) * delta
        self.lazy[node] += delta

    def _push(self, node: int, start: int, end: int) -> None:
        pending = self.lazy[node]
        if pending == 0 or end - start == 1:
            return
        middle = (start + end) // 2
        self._apply(node * 2, start, middle, pending)
        self._apply(node * 2 + 1, middle, end, pending)
        self.lazy[node] = 0

    def _range_add(self, node: int, start: int, end: int, left: int, right: int, delta: int) -> None:
        if right <= start or end <= left:
            return
        if left <= start and end <= right:
            self._apply(node, start, end, delta)
            return
        self._push(node, start, end)
        middle = (start + end) // 2
        self._range_add(node * 2, start, middle, left, right, delta)
        self._range_add(node * 2 + 1, middle, end, left, right, delta)
        self.tree[node] = self.tree[node * 2] + self.tree[node * 2 + 1]

    def range_add(self, left: int, right: int, delta: int) -> None:
        self._validate(left, right)
        if left != right and self.n:
            self._range_add(1, 0, self.n, left, right, delta)

    def _range_sum(self, node: int, start: int, end: int, left: int, right: int) -> int:
        if right <= start or end <= left:
            return 0
        if left <= start and end <= right:
            return self.tree[node]
        self._push(node, start, end)
        middle = (start + end) // 2
        return self._range_sum(node * 2, start, middle, left, right) + self._range_sum(node * 2 + 1, middle, end, left, right)

    def range_sum(self, left: int, right: int) -> int:
        self._validate(left, right)
        if left == right or not self.n:
            return 0
        return self._range_sum(1, 0, self.n, left, right)

    def _validate(self, left: int, right: int) -> None:
        if not 0 <= left <= right <= self.n:
            raise IndexError("Invalid range")
