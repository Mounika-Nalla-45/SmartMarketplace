"""Session 13: approximate membership filters with exact verification helpers."""
from __future__ import annotations
import hashlib, math


def _hashes(item: str, count: int, modulus: int):
    raw = item.encode("utf-8")
    digest = hashlib.blake2b(raw, digest_size=16).digest()
    h1 = int.from_bytes(digest[:8], "big")
    h2 = int.from_bytes(digest[8:], "big") | 1
    for i in range(count):
        yield (h1 + i * h2 + i * i) % modulus


class BloomFilter:
    def __init__(self, capacity: int, false_positive_rate: float = 0.01):
        if capacity <= 0 or not 0 < false_positive_rate < 1:
            raise ValueError("capacity must be positive and false_positive_rate in (0,1)")
        self.capacity = int(capacity)
        self.target_fpr = float(false_positive_rate)
        self.bit_count = max(8, math.ceil(-capacity * math.log(false_positive_rate) / math.log(2) ** 2))
        self.hash_count = max(1, round(self.bit_count / capacity * math.log(2)))
        self.bits = bytearray((self.bit_count + 7) // 8)
        self.inserted = 0

    def add(self, item: object) -> None:
        value = str(item)
        for pos in _hashes(value, self.hash_count, self.bit_count):
            self.bits[pos // 8] |= 1 << (pos % 8)
        self.inserted += 1

    def might_contain(self, item: object) -> bool:
        value = str(item)
        return all(self.bits[pos // 8] & (1 << (pos % 8)) for pos in _hashes(value, self.hash_count, self.bit_count))

    @property
    def memory_bytes(self) -> int:
        return len(self.bits)

    @property
    def estimated_fpr(self) -> float:
        return (1 - math.exp(-self.hash_count * self.inserted / self.bit_count)) ** self.hash_count


class CountingBloomFilter:
    """Counting Bloom filter; caller must only remove previously inserted items."""
    def __init__(self, capacity: int, false_positive_rate: float = 0.01, counter_bits: int = 4):
        self._base = BloomFilter(capacity, false_positive_rate)
        self.counters = [0] * self._base.bit_count
        self.max_counter = (1 << counter_bits) - 1

    def add(self, item: object) -> None:
        for pos in _hashes(str(item), self._base.hash_count, self._base.bit_count):
            self.counters[pos] = min(self.max_counter, self.counters[pos] + 1)

    def remove(self, item: object) -> None:
        positions = list(_hashes(str(item), self._base.hash_count, self._base.bit_count))
        if not all(self.counters[p] > 0 for p in positions):
            raise ValueError("item is not represented; refusing unsafe deletion")
        for p in positions: self.counters[p] -= 1

    def might_contain(self, item: object) -> bool:
        return all(self.counters[p] > 0 for p in _hashes(str(item), self._base.hash_count, self._base.bit_count))

    @property
    def memory_bytes(self) -> int:
        return len(self.counters)  # Python integer storage is larger; logical counter count is reported.


class ScalableBloomFilter:
    def __init__(self, initial_capacity: int = 100, false_positive_rate: float = 0.01, growth: float = 2.0):
        if growth <= 1: raise ValueError("growth must exceed one")
        self.initial_capacity, self.target_fpr, self.growth = initial_capacity, false_positive_rate, growth
        self.filters: list[BloomFilter] = []
        self.added = 0

    def add(self, item: object) -> None:
        if not self.filters or self.filters[-1].inserted >= self.filters[-1].capacity:
            idx = len(self.filters)
            self.filters.append(BloomFilter(math.ceil(self.initial_capacity * self.growth ** idx), self.target_fpr / (2 ** (idx + 1))))
        self.filters[-1].add(item); self.added += 1

    def might_contain(self, item: object) -> bool:
        return any(f.might_contain(item) for f in self.filters)

    @property
    def memory_bytes(self) -> int: return sum(f.memory_bytes for f in self.filters)


class CuckooFilterTrace:
    """Deterministic teaching trace; not a production cuckoo-filter implementation."""
    @staticmethod
    def example():
        return [
            {"step": 1, "operation": "insert", "action": "place fingerprint in bucket A"},
            {"step": 2, "operation": "collision", "action": "relocate existing fingerprint to its alternate bucket"},
            {"step": 3, "operation": "lookup", "action": "check candidate buckets using fingerprint"},
            {"step": 4, "operation": "delete", "action": "remove matching fingerprint from either candidate bucket"},
        ]


def evaluate_bloom(inserted, absent, capacity=None, fpr=0.01):
    values = list(inserted); bloom = BloomFilter(capacity or max(1, len(values)), fpr)
    for value in values: bloom.add(value)
    false_negatives = sum(not bloom.might_contain(x) for x in values)
    false_positives = sum(bloom.might_contain(x) for x in absent)
    return {"inserted": len(values), "absent_tested": len(absent), "false_negatives": false_negatives,
            "false_positives": false_positives, "observed_fpr": false_positives / max(1, len(absent)),
            "expected_fpr_approx": bloom.estimated_fpr, "memory_bytes": bloom.memory_bytes,
            "bit_count": bloom.bit_count, "hash_count": bloom.hash_count, "filter": bloom}
