"""Mo's algorithm and sorted square-root block range-distinct queries."""
from math import isqrt
from collections.abc import Sequence

def mo_distinct_counts(values: Sequence[int], queries: Sequence[tuple[int, int]]) -> tuple[list[int], int]:
    """Return distinct counts for half-open queries and pointer movement count."""
    n = len(values)
    block = max(1, isqrt(max(1, n)))
    ordered = sorted(enumerate(queries), key=lambda item: (item[1][0] // block, item[1][1] if (item[1][0] // block) % 2 == 0 else -item[1][1]))
    counts: dict[int, int] = {}
    current_left = current_right = movements = 0
    answers = [0] * len(queries)
    distinct = 0

    def add(value: int) -> None:
        nonlocal distinct
        old = counts.get(value, 0)
        counts[value] = old + 1
        if old == 0:
            distinct += 1

    def remove(value: int) -> None:
        nonlocal distinct
        old = counts[value]
        if old == 1:
            del counts[value]
            distinct -= 1
        else:
            counts[value] = old - 1

    for query_index, (left, right) in ordered:
        if not 0 <= left <= right <= n:
            raise IndexError("Invalid query range")
        while current_left > left:
            current_left -= 1; add(values[current_left]); movements += 1
        while current_right < right:
            add(values[current_right]); current_right += 1; movements += 1
        while current_left < left:
            remove(values[current_left]); current_left += 1; movements += 1
        while current_right > right:
            current_right -= 1; remove(values[current_right]); movements += 1
        answers[query_index] = distinct
    return answers, movements

class SqrtDistinctIndex:
    """Sorted-block decomposition; each query combines full blocks and edges."""
    def __init__(self, values: Sequence[int]) -> None:
        self.values = list(values)
        self.block_size = max(1, isqrt(max(1, len(values))))

    def distinct_count(self, left: int, right: int) -> int:
        if not 0 <= left <= right <= len(self.values):
            raise IndexError("Invalid query range")
        seen: set[int] = set()
        i = left
        while i < right and i % self.block_size:
            seen.add(self.values[i]); i += 1
        while i + self.block_size <= right:
            seen.update(self.values[i:i + self.block_size]); i += self.block_size
        while i < right:
            seen.add(self.values[i]); i += 1
        return len(seen)

def naive_distinct_counts(values: Sequence[int], queries: Sequence[tuple[int, int]]) -> list[int]:
    return [len(set(values[left:right])) for left, right in queries]
