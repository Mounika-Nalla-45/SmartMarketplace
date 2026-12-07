"""Heavy-light decomposition and safe dynamic category moves."""
from modules.m2.session_07.range_structures import FenwickTree
class HeavyLightDecomposition:
    def __init__(self, adjacency: dict[str, list[str]], values: dict[str, int], root: str) -> None:
        self.adj = adjacency
        self.values = values
        self.parent: dict[str, str | None] = {root: None}
        self.depth = {root: 0}
        self.size: dict[str, int] = {}
        self.heavy: dict[str, str | None] = {}
        self.head: dict[str, str] = {}
        self.position: dict[str, int] = {}
        self.base: list[int] = []
        self._dfs_size(root, None)
        self._decompose(root, root)
        self.range_index = FenwickTree(self.base)

    def _dfs_size(self, node: str, parent: str | None) -> int:
        size, best_child, best_size = 1, None, 0
        for child in self.adj.get(node, []):
            if child == parent:
                continue
            self.parent[child] = node
            self.depth[child] = self.depth[node] + 1
            child_size = self._dfs_size(child, node)
            size += child_size
            if child_size > best_size:
                best_child, best_size = child, child_size
        self.size[node], self.heavy[node] = size, best_child
        return size

    def _decompose(self, node: str, chain_head: str) -> None:
        self.head[node] = chain_head
        self.position[node] = len(self.base)
        self.base.append(self.values.get(node, 0))
        heavy = self.heavy[node]
        if heavy is not None:
            self._decompose(heavy, chain_head)
        for child in self.adj.get(node, []):
            if child != self.parent[node] and child != heavy:
                self._decompose(child, child)

    def path_sum(self, a: str, b: str) -> int:
        if a not in self.position or b not in self.position:
            raise KeyError("Unknown category")
        total = 0
        while self.head[a] != self.head[b]:
            if self.depth[self.head[a]] < self.depth[self.head[b]]:
                a, b = b, a
            h = self.head[a]
            total += self.range_index.range_sum(self.position[h], self.position[a] + 1)
            parent = self.parent[h]
            if parent is None:
                break
            a = parent
        lo, hi = sorted((self.position[a], self.position[b]))
        return total + self.range_index.range_sum(lo, hi + 1)

    def naive_path_sum(self, a: str, b: str) -> int:
        """Reference path sum using parent chains, for correctness comparisons."""
        ancestors: dict[str, int] = {}
        current: str | None = a
        running = 0
        while current is not None:
            ancestors[current] = running + self.values.get(current, 0)
            running = ancestors[current]
            current = self.parent[current]
        path_b: list[str] = []
        current = b
        while current not in ancestors:
            path_b.append(current)
            parent = self.parent[current]
            if parent is None:
                raise ValueError("Nodes are in different trees")
            current = parent
        lca = current
        sum_a_to_lca = ancestors[lca]
        sum_b_to_lca = sum(self.values.get(node, 0) for node in path_b)
        return sum_a_to_lca + sum_b_to_lca

class DynamicCategoryForest:
    """Adjacency-backed reference for link/cut traces; rejects cycles."""
    def __init__(self, parent: dict[str, str | None]) -> None:
        self.parent = dict(parent)
        self._validate_forest()

    def _validate_forest(self) -> None:
        for node in self.parent:
            seen: set[str] = set()
            current: str | None = node
            while current is not None:
                if current in seen:
                    raise ValueError("Category relationships contain a cycle")
                seen.add(current)
                current = self.parent.get(current)

    def move(self, node: str, new_parent: str | None) -> None:
        if node not in self.parent or (new_parent is not None and new_parent not in self.parent):
            raise KeyError("Unknown category")
        if new_parent == node:
            raise ValueError("A category cannot be its own parent")
        current = new_parent
        while current is not None:
            if current == node:
                raise ValueError("Move would create a cycle")
            current = self.parent[current]
        self.parent[node] = new_parent

    def path_to_root(self, node: str) -> list[str]:
        if node not in self.parent:
            raise KeyError("Unknown category")
        path = []
        current: str | None = node
        while current is not None:
            path.append(current)
            current = self.parent[current]
        return path

    def link_cut_trace(self, node: str, new_parent: str) -> list[dict[str, str]]:
        old_parent = self.parent[node]
        return [
            {"operation": "access", "node": node},
            {"operation": "cut", "node": node, "old_parent": old_parent or "ROOT"},
            {"operation": "link", "node": node, "new_parent": new_parent},
            {"operation": "access", "node": new_parent},
        ]
