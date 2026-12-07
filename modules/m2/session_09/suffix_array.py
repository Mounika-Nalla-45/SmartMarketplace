"""Suffix array, Kasai LCP and per-document exact substring lookup."""
from collections.abc import Sequence

def build_suffix_array(text: str) -> list[int]:
    n = len(text)
    suffixes = list(range(n))
    rank = [ord(ch) for ch in text]
    step = 1
    while step < n:
        suffixes.sort(key=lambda i: (rank[i], rank[i + step] if i + step < n else -1))
        new_rank = [0] * n
        for j in range(1, n):
            a, b = suffixes[j - 1], suffixes[j]
            new_rank[b] = new_rank[a] + ((rank[a], rank[a + step] if a + step < n else -1) != (rank[b], rank[b + step] if b + step < n else -1))
        rank = new_rank
        if rank[suffixes[-1]] == n - 1:
            break
        step *= 2
    return suffixes

def build_lcp(text: str, suffix_array: Sequence[int]) -> list[int]:
    n = len(text)
    inverse = [0] * n
    for rank, pos in enumerate(suffix_array):
        inverse[pos] = rank
    lcp = [0] * n
    common = 0
    for i in range(n):
        rank = inverse[i]
        if rank == 0:
            continue
        j = suffix_array[rank - 1]
        while i + common < n and j + common < n and text[i + common] == text[j + common]:
            common += 1
        lcp[rank] = common
        common = max(0, common - 1)
    return lcp

class DescriptionSuffixIndex:
    """Separate index per description prevents matches crossing documents."""
    def __init__(self, documents: Sequence[str]) -> None:
        self.documents = list(documents)
        self.indexes = []
        for document in self.documents:
            suffix_array = build_suffix_array(document)
            self.indexes.append((document, suffix_array, build_lcp(document, suffix_array)))

    @staticmethod
    def _contains_with_suffix_array(document: str, suffix_array: Sequence[int], pattern: str) -> bool:
        low, high = 0, len(suffix_array)
        while low < high:
            middle = (low + high) // 2
            suffix = document[suffix_array[middle]:]
            if suffix < pattern:
                low = middle + 1
            else:
                high = middle
        return low < len(suffix_array) and document[suffix_array[low]:].startswith(pattern)

    def find(self, pattern: str) -> list[int]:
        if not pattern:
            return list(range(len(self.documents)))
        return [i for i, (doc, sa, _lcp) in enumerate(self.indexes)
                if self._contains_with_suffix_array(doc, sa, pattern)]

    def repeated_prefix_evidence(self, document_index: int) -> list[tuple[int, int]]:
        _doc, sa, lcp = self.indexes[document_index]
        return [(sa[i], value) for i, value in enumerate(lcp) if value > 0]

def dc3_guided_trace(text: str) -> list[dict[str, object]]:
    """Explain DC3/skew phases; this is a teaching trace, not a DC3 implementation."""
    positions = list(range(len(text)))
    sample = [i for i in positions if i % 3 != 0]
    mod0 = [i for i in positions if i % 3 == 0]
    return [
        {"phase": "Sample positions", "positions": sample, "explanation": "Select suffixes at positions 1 and 2 modulo 3."},
        {"phase": "Radix-sort triples", "positions": sample, "explanation": "Sort sampled suffixes by their first three symbols and assign ranks."},
        {"phase": "Sort mod-0 suffixes", "positions": mod0, "explanation": "Use the first symbol and sampled rank."},
        {"phase": "Merge", "positions": positions, "explanation": "Merge sampled and mod-0 suffix orders using rank comparisons."},
    ]
