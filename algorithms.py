"""Algorithm implementations for the Smart Marketplace Analytics prototype.

The module keeps the original project API while adding measurable, reproducible
experiments for AEDS Sessions 1-6. All approximate methods are explicitly
separated from exact verification.
"""
from __future__ import annotations

import hashlib
import math
import random
import re
import statistics
import time
from bisect import bisect_right
from collections import Counter, defaultdict
from collections.abc import Iterable, Sequence
from functools import lru_cache
from typing import Any

import numpy as np

_TOKEN_RE = re.compile(r"[a-z0-9]+")


def tokenize(text: str | None) -> list[str]:
    """Lowercase alphanumeric tokenisation shared by lexical algorithms."""
    return _TOKEN_RE.findall((text or "").casefold())


def keyword_score(query: str, product: dict[str, Any]) -> float:
    """A small BM25-inspired lexical score; deterministic and dependency-free."""
    terms = set(tokenize(query))
    if not terms:
        return 0.0
    text = " ".join(str(product.get(k, "")) for k in ("title", "description", "category"))
    counts = Counter(tokenize(text))
    return sum(1.0 + math.log1p(counts[t]) for t in terms if counts[t]) / len(terms)


@lru_cache(maxsize=100_000)
def _cached_vector(text: str, dimensions: int) -> tuple[float, ...]:
    """Cached deterministic feature-hash vector to avoid repeated product work."""
    vec = np.zeros(dimensions, dtype=np.float64)
    for token in tokenize(text):
        digest = hashlib.blake2b(token.encode("utf-8"), digest_size=8).digest()
        h = int.from_bytes(digest, "big")
        vec[h % dimensions] += 1.0 if (h >> 8) & 1 else -1.0
    norm = float(np.linalg.norm(vec))
    if norm:
        vec /= norm
    return tuple(float(x) for x in vec)


def fixed_vector(text: str, dimensions: int = 64) -> np.ndarray:
    """Deterministic feature-hash vector; no paid model/API required."""
    return np.asarray(_cached_vector(text, dimensions), dtype=np.float64)


def cosine_similarity(a: Sequence[float], b: Sequence[float]) -> float:
    na, nb = float(np.linalg.norm(a)), float(np.linalg.norm(b))
    return float(np.dot(a, b) / (na * nb)) if na and nb else 0.0


def _product_text(product: dict[str, Any]) -> str:
    return " ".join(str(product.get(k, "")) for k in ("title", "description", "category"))


def search_products(
    products: Sequence[dict[str, Any]],
    query: str,
    max_price: float = 60000,
    category: str = "All",
    in_stock: bool = True,
    mode: str = "Hybrid",
    limit: int = 30,
) -> list[dict[str, Any]]:
    """Filter first, then rank; cached product vectors make repeated queries cheaper."""
    q = (query or "").strip()
    qvec = fixed_vector(q)
    candidates: list[dict[str, Any]] = []
    for p in products:
        price = float(p.get("price", p.get("price_inr", 0)) or 0)
        stock = int(p.get("stock", p.get("stock_quantity", 0)) or 0)
        cat = str(p.get("category", ""))
        if price > float(max_price) or (category != "All" and not cat.startswith(category)):
            continue
        if in_stock and stock <= 0:
            continue
        kw = keyword_score(q, p)
        semantic = cosine_similarity(qvec, fixed_vector(_product_text(p)))
        if mode == "Keyword":
            score = kw
        elif mode == "Vector":
            score = semantic
        else:
            score = 0.55 * kw + 0.45 * semantic
        phrase = 1.0 if q and q.casefold() in str(p.get("title", "")).casefold() else 0.0
        score += 0.08 * phrase + (0.02 if stock > 0 else 0.0)
        candidates.append({
            **p,
            "keyword_score": round(kw, 4),
            "vector_score": round(semantic, 4),
            "rank_score": round(score, 4),
        })
    candidates.sort(key=lambda x: (-x["rank_score"], int(x.get("id", 0))))
    return candidates[:max(0, int(limit))]


def linear_scan(
    products: Sequence[dict[str, Any]],
    query: str = "",
    max_price: float = 60000,
    category: str = "All",
    in_stock: bool = True,
) -> dict[str, Any]:
    """Exact baseline scan with transparent record and predicate counters."""
    q = set(tokenize(query))
    result: list[dict[str, Any]] = []
    records_examined = comparisons = 0
    for p in products:
        records_examined += 1
        comparisons += 1
        price = float(p.get("price", p.get("price_inr", 0)) or 0)
        if price > max_price:
            continue
        comparisons += 1
        if category != "All" and not str(p.get("category", "")).startswith(category):
            continue
        comparisons += 1
        stock = int(p.get("stock", p.get("stock_quantity", 0)) or 0)
        if in_stock and stock <= 0:
            continue
        if q:
            comparisons += 1
            words = set(tokenize(_product_text(p)))
            if not q.issubset(words):
                continue
        result.append(p)
    return {
        "products": result,
        "product_ids": [int(p["id"]) for p in result],
        "records_examined": records_examined,
        "predicate_comparisons": comparisons,
    }


def correctness_oracle(
    products: Sequence[dict[str, Any]],
    query: str = "",
    max_price: float = 60000,
    category: str = "All",
    in_stock: bool = True,
) -> list[int]:
    """Declarative reference implementation used only for correctness checks."""
    q = set(tokenize(query))
    return [
        int(p["id"]) for p in products
        if float(p.get("price", p.get("price_inr", 0)) or 0) <= max_price
        and (category == "All" or str(p.get("category", "")).startswith(category))
        and (not in_stock or int(p.get("stock", p.get("stock_quantity", 0)) or 0) > 0)
        and (not q or q.issubset(set(tokenize(_product_text(p)))))
    ]


def block_reads(record_count: int, records_per_block: int = 16) -> int:
    if record_count < 0 or records_per_block <= 0:
        raise ValueError("record_count must be non-negative and block size positive")
    return math.ceil(record_count / records_per_block)


def _median_ms(samples: Sequence[float]) -> float:
    return float(statistics.median(samples)) if samples else 0.0


def memory_layout_experiment(
    products: Sequence[dict[str, Any]], repetitions: int = 7, seed: int = 42
) -> dict[str, Any]:
    """Compare sequential and shuffled-reference traversal with repeated trials.

    This is a Python-level locality proxy, not a hardware cache-counter measurement.
    """
    items = list(products)
    scattered = list(items)
    random.Random(seed).shuffle(scattered)

    def measure(data: Sequence[dict[str, Any]]) -> tuple[float, int]:
        start = time.perf_counter()
        checksum = 0
        for p in data:
            checksum += int(float(p.get("price", 0)) * 100) + int(p.get("stock", 0))
        return (time.perf_counter() - start) * 1000, checksum

    sequential, indirect = [], []
    seq_sum = ind_sum = 0
    for _ in range(max(1, repetitions)):
        t, seq_sum = measure(items)
        sequential.append(t)
        t, ind_sum = measure(scattered)
        indirect.append(t)
    return {
        "records": len(items),
        "repetitions": max(1, repetitions),
        "sequential_median_ms": round(_median_ms(sequential), 6),
        "indirect_median_ms": round(_median_ms(indirect), 6),
        "sequential_trials_ms": [round(x, 6) for x in sequential],
        "indirect_trials_ms": [round(x, 6) for x in indirect],
        "checksums_match": seq_sum == ind_sum,
        "checksum": seq_sum,
        "measurement_note": "Python traversal proxy; not direct CPU cache-miss or branch-counter data.",
    }


class EventBuffer:
    """Resizable event buffer that doubles capacity and exposes every resize."""
    def __init__(self, initial_capacity: int = 1) -> None:
        if initial_capacity < 1:
            raise ValueError("initial_capacity must be at least one")
        self._data: list[Any | None] = [None] * initial_capacity
        self.size = 0
        self.copies = 0
        self.trace: list[dict[str, int | bool]] = []

    @property
    def capacity(self) -> int:
        return len(self._data)

    def append(self, event: Any) -> None:
        before = self.capacity
        resized = self.size == self.capacity
        copied = 0
        if resized:
            new_data: list[Any | None] = [None] * (self.capacity * 2)
            for i in range(self.size):
                new_data[i] = self._data[i]
                copied += 1
            self.copies += copied
            self._data = new_data
        self._data[self.size] = event
        self.size += 1
        self.trace.append({
            "append": self.size,
            "capacity_before": before,
            "capacity_after": self.capacity,
            "copies_this_append": copied,
            "total_copies": self.copies,
            "resized": resized,
        })

    def values(self) -> list[Any]:
        return list(self._data[:self.size])


def event_buffer_experiment(appends: int = 16) -> dict[str, Any]:
    buffer = EventBuffer()
    for i in range(appends):
        buffer.append({"event_id": i + 1})
    return {
        "appends": appends,
        "final_capacity": buffer.capacity,
        "total_copies": buffer.copies,
        "total_unit_writes": appends + buffer.copies,
        "copy_bound_2n": buffer.copies < 2 * appends,
        "trace": buffer.trace,
    }


def fingerprint(text: str, bits: int = 64) -> int:
    if not 1 <= bits <= 64:
        raise ValueError("bits must be between 1 and 64")
    digest = hashlib.blake2b(text.casefold().encode("utf-8"), digest_size=8).digest()
    return int.from_bytes(digest, "big") & ((1 << bits) - 1)


def fingerprint_duplicate_experiment(
    descriptions: Sequence[str], bits: int = 2
) -> dict[str, Any]:
    """Generate fingerprint candidates and exact-verify before declaring duplicates."""
    buckets: dict[int, list[tuple[int, str]]] = defaultdict(list)
    candidates: list[dict[str, Any]] = []
    exact_duplicates: list[tuple[int, int]] = []
    candidate_comparisons = 0
    for idx, text in enumerate(descriptions):
        fp = fingerprint(text, bits)
        for previous_idx, previous_text in buckets[fp]:
            candidate_comparisons += 1
            exact = previous_text.casefold() == text.casefold()
            candidates.append({
                "index_a": previous_idx,
                "index_b": idx,
                "fingerprint": fp,
                "exact_match": exact,
            })
            if exact:
                exact_duplicates.append((previous_idx, idx))
        buckets[fp].append((idx, text))
    n = len(descriptions)
    naive_comparisons = n * (n - 1) // 2
    return {
        "fingerprint_bits": bits,
        "fingerprint_space": 1 << bits,
        "items": n,
        "candidate_comparisons": candidate_comparisons,
        "naive_pairwise_comparisons": naive_comparisons,
        "collision_candidates": sum(not x["exact_match"] for x in candidates),
        "exact_duplicates": exact_duplicates,
        "candidates": candidates,
    }


def near_duplicate_candidates(products: Sequence[dict[str, Any]], threshold: float = 0.82) -> list[dict[str, Any]]:
    """Token-set Jaccard candidates, pruned by a token inverted index."""
    sample = list(products[:1000])
    token_sets = [set(tokenize(str(p.get("title", "")) + " " + str(p.get("description", ""))))
                  for p in sample]
    inverted: dict[str, set[int]] = defaultdict(set)
    for i, tokens in enumerate(token_sets):
        for token in tokens:
            inverted[token].add(i)
    pairs: set[tuple[int, int]] = set()
    for ids in inverted.values():
        ordered = sorted(ids)
        for pos, a in enumerate(ordered):
            for b in ordered[pos + 1:]:
                pairs.add((a, b))
    result = []
    for i, j in sorted(pairs):
        a, b = token_sets[i], token_sets[j]
        union = a | b
        score = len(a & b) / len(union) if union else 0.0
        if score >= threshold:
            pa, pb = sample[i], sample[j]
            result.append({
                "product_a": pa["id"], "product_b": pb["id"],
                "similarity": round(score, 3),
                "exact_match": (pa.get("title"), pa.get("description")) ==
                               (pb.get("title"), pb.get("description")),
            })
            if len(result) >= 500:
                break
    return result


def percentile(values: Sequence[float], p: float) -> float:
    if not values:
        return 0.0
    if not 0 <= p <= 100:
        raise ValueError("percentile must be between 0 and 100")
    return float(np.percentile(np.asarray(values, dtype=np.float64), p))


def approximate_unique_count(values: Iterable[Any], precision: int = 10) -> int:
    """HyperLogLog-style estimate with small-range linear-counting correction."""
    if not 4 <= precision <= 16:
        raise ValueError("precision must be between 4 and 16")
    m = 1 << precision
    registers = [0] * m
    for value in values:
        h = int.from_bytes(hashlib.sha256(str(value).encode("utf-8")).digest()[:8], "big")
        index = h & (m - 1)
        remainder = h >> precision
        rank = (64 - precision + 1) if remainder == 0 else (64 - precision) - remainder.bit_length() + 1
        registers[index] = max(registers[index], rank)
    alpha = 0.7213 / (1 + 1.079 / m)
    estimate = alpha * m * m / sum(2.0 ** (-r) for r in registers)
    zero_registers = registers.count(0)
    if estimate <= 2.5 * m and zero_registers:
        estimate = m * math.log(m / zero_registers)
    return max(0, round(estimate))


def benchmark_scan(products: Sequence[dict[str, Any]], price_limit: float = 60000,
                   repetitions: int = 7) -> tuple[int, float, int]:
    """Backward-compatible API: (match_count, median_ms, records_examined)."""
    samples: list[float] = []
    count = 0
    for _ in range(max(1, repetitions)):
        start = time.perf_counter()
        result = [p for p in products
                  if float(p.get("price", 0)) <= price_limit and int(p.get("stock", 0)) > 0]
        samples.append((time.perf_counter() - start) * 1000)
        count = len(result)
    return count, round(_median_ms(samples), 6), len(products)


def profile_optimization(products: Sequence[dict[str, Any]], query: str = "laptop",
                          repetitions: int = 9) -> dict[str, Any]:
    """Compare repeated text normalisation with precomputed normalised catalogue text."""
    q = query.casefold().strip()
    def baseline() -> list[int]:
        return [int(p["id"]) for p in products
                if q in (str(p.get("title", "")) + " " + str(p.get("description", ""))).casefold()]
    prepared = [(int(p["id"]), (str(p.get("title", "")) + " " +
                                str(p.get("description", ""))).casefold()) for p in products]
    def optimized() -> list[int]:
        return [pid for pid, text in prepared if q in text]
    baseline_times, optimized_times = [], []
    baseline_ids = optimized_ids = []
    for _ in range(max(1, repetitions)):
        start = time.perf_counter(); baseline_ids = baseline()
        baseline_times.append((time.perf_counter() - start) * 1000)
        start = time.perf_counter(); optimized_ids = optimized()
        optimized_times.append((time.perf_counter() - start) * 1000)
    b, o = _median_ms(baseline_times), _median_ms(optimized_times)
    return {
        "query": query, "records": len(products), "repetitions": max(1, repetitions),
        "baseline_median_ms": round(b, 6), "optimized_median_ms": round(o, 6),
        "baseline_trials_ms": [round(x, 6) for x in baseline_times],
        "optimized_trials_ms": [round(x, 6) for x in optimized_times],
        "same_results": baseline_ids == optimized_ids,
        "baseline_matches": len(baseline_ids), "optimized_matches": len(optimized_ids),
        "speedup_ratio": round(b / o, 4) if o > 0 else None,
        "interpretation": "Measured on this run; retain the change only if repeated trials show a stable benefit.",
    }


def compare_access_models(products: Sequence[dict[str, Any]], price_limit: float = 60000,
                          batch_limits: Sequence[float] = (30000, 45000, 60000, 75000)) -> dict[str, Any]:
    """Compare scan, price-sorted index, and one-pass batched threshold queries."""
    start = time.perf_counter()
    scan_ids = [int(p["id"]) for p in products
                if float(p.get("price", 0)) <= price_limit and int(p.get("stock", 0)) > 0]
    scan_ms = (time.perf_counter() - start) * 1000

    start = time.perf_counter()
    price_index = sorted((float(p.get("price", 0)), i, p) for i, p in enumerate(products))
    build_ms = (time.perf_counter() - start) * 1000
    keys = [entry[0] for entry in price_index]
    start = time.perf_counter()
    boundary = bisect_right(keys, price_limit)
    indexed_ids = [int(p["id"]) for _, _, p in price_index[:boundary] if int(p.get("stock", 0)) > 0]
    index_query_ms = (time.perf_counter() - start) * 1000

    limits = list(batch_limits)
    start = time.perf_counter()
    batched = {limit: [] for limit in limits}
    for p in products:
        if int(p.get("stock", 0)) <= 0:
            continue
        price = float(p.get("price", 0))
        pid = int(p["id"])
        for limit in limits:
            if price <= limit:
                batched[limit].append(pid)
    batch_ms = (time.perf_counter() - start) * 1000
    return {
        "records": len(products),
        "scan": {"query_ms": round(scan_ms, 6), "records_examined": len(products), "result_ids": scan_ids},
        "sorted_index": {
            "build_ms": round(build_ms, 6), "query_ms": round(index_query_ms, 6),
            "records_examined_in_prefix": boundary, "result_ids": indexed_ids,
            "complexity": "O(n log n) build; O(log n + m) query where m is the price-qualified prefix scanned",
        },
        "batch": {
            "query_count": len(limits), "shared_pass_ms": round(batch_ms, 6),
            "records_examined": len(products), "result_counts": {str(k): len(v) for k, v in batched.items()},
            "complexity": "O(nq) for n products and q thresholds in this straightforward shared-pass implementation",
        },
        "scan_index_equivalent": sorted(scan_ids) == sorted(indexed_ids),
    }


def shard_replica_experiment(products: Sequence[dict[str, Any]], shards: int = 4) -> list[dict[str, Any]]:
    if shards < 1:
        raise ValueError("shards must be at least one")
    buckets: list[list[dict[str, Any]]] = [[] for _ in range(shards)]
    for p in products:
        buckets[int(p["id"]) % shards].append(p)
    return [{
        "shard": i,
        "primary_records": len(buckets[i]),
        "replica_records": len(buckets[i]),
        "sample_ids": [p["id"] for p in buckets[i][:5]],
    } for i in range(shards)]
