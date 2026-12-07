"""Path-copying persistent segment tree for immutable catalogue snapshots."""
from dataclasses import dataclass
from collections.abc import Sequence

@dataclass(frozen=True, slots=True)
class Node:
    total: int
    left: "Node | None" = None
    right: "Node | None" = None

class PersistentRangeSum:
    """Each point update creates a new root; old versions remain queryable."""
    def __init__(self, values: Sequence[int]) -> None:
        self.n = len(values)
        self.roots: list[Node | None] = [self._build(values, 0, self.n) if self.n else None]
        self.nodes_created = self._count_nodes(self.roots[0])

    def _build(self, values: Sequence[int], lo: int, hi: int) -> Node:
        if hi - lo == 1:
            return Node(int(values[lo]))
        mid = (lo + hi) // 2
        left, right = self._build(values, lo, mid), self._build(values, mid, hi)
        return Node(left.total + right.total, left, right)

    def _count_nodes(self, node: Node | None) -> int:
        if node is None:
            return 0
        return 1 + self._count_nodes(node.left) + self._count_nodes(node.right)

    def update(self, version: int, index: int, value: int) -> int:
        if not 0 <= version < len(self.roots):
            raise IndexError("Unknown version")
        if not 0 <= index < self.n:
            raise IndexError("Index outside snapshot")
        root = self.roots[version]
        assert root is not None
        new_root, created = self._update(root, 0, self.n, index, int(value))
        self.roots.append(new_root)
        self.nodes_created += created
        return len(self.roots) - 1

    def _update(self, node: Node, lo: int, hi: int, index: int, value: int) -> tuple[Node, int]:
        if hi - lo == 1:
            return Node(value), 1
        mid = (lo + hi) // 2
        left, right = node.left, node.right
        if index < mid:
            assert left is not None
            left, created = self._update(left, lo, mid, index, value)
        else:
            assert right is not None
            right, created = self._update(right, mid, hi, index, value)
        return Node(left.total + right.total, left, right), created + 1

    def range_sum(self, version: int, left: int, right: int) -> int:
        if not 0 <= version < len(self.roots) or not 0 <= left <= right <= self.n:
            raise IndexError("Invalid version or range")
        root = self.roots[version]
        return 0 if root is None or left == right else self._query(root, 0, self.n, left, right)

    def _query(self, node: Node, lo: int, hi: int, ql: int, qr: int) -> int:
        if qr <= lo or hi <= ql:
            return 0
        if ql <= lo and hi <= qr:
            return node.total
        mid = (lo + hi) // 2
        return self._query(node.left, lo, mid, ql, qr) + self._query(node.right, mid, hi, ql, qr)  # type: ignore[arg-type]

    def version_count(self) -> int:
        return len(self.roots)
