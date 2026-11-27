import unittest

from algorithms import (
    EventBuffer,
    approximate_unique_count,
    block_reads,
    compare_access_models,
    correctness_oracle,
    event_buffer_experiment,
    fingerprint_duplicate_experiment,
    linear_scan,
    memory_layout_experiment,
    profile_optimization,
    search_products,
)

FIXTURE = [
    {"id": 1, "title": "Lightweight Laptop", "description": "Laptop for programming", "category": "Electronics/Computers", "price": 52000, "stock": 4},
    {"id": 2, "title": "Gaming Laptop", "description": "Powerful graphics computer", "category": "Electronics/Computers", "price": 78000, "stock": 2},
    {"id": 3, "title": "Laptop Case", "description": "Protective laptop bag", "category": "Fashion/Bags", "price": 1500, "stock": 0},
    {"id": 4, "title": "Wireless Headphones", "description": "Clear sound", "category": "Electronics/Audio", "price": 4000, "stock": 10},
    {"id": 5, "title": "Student Laptop", "description": "Portable laptop for programming", "category": "Electronics/Computers", "price": 59000, "stock": 3},
]

class M1SessionTests(unittest.TestCase):
    def test_s1_scan_matches_oracle_and_counts_all_records(self):
        result = linear_scan(FIXTURE, "laptop", 60000, "Electronics", True)
        expected = correctness_oracle(FIXTURE, "laptop", 60000, "Electronics", True)
        self.assertEqual(sorted(result["product_ids"]), sorted(expected))
        self.assertEqual(result["records_examined"], len(FIXTURE))
        self.assertGreaterEqual(result["predicate_comparisons"], len(FIXTURE))

    def test_s1_block_read_simulation(self):
        self.assertEqual(block_reads(20, 16), 2)
        self.assertEqual(block_reads(0, 16), 0)

    def test_s2_layout_experiment_uses_identical_values(self):
        result = memory_layout_experiment(FIXTURE, repetitions=3)
        self.assertTrue(result["checksums_match"])
        self.assertEqual(len(result["sequential_trials_ms"]), 3)
        self.assertEqual(len(result["indirect_trials_ms"]), 3)

    def test_s3_event_buffer_doubles_and_preserves_events(self):
        buffer = EventBuffer()
        for i in range(9):
            buffer.append(i)
        self.assertEqual(buffer.values(), list(range(9)))
        self.assertEqual(buffer.capacity, 16)
        self.assertEqual(buffer.copies, 15)

    def test_s3_copy_bound(self):
        result = event_buffer_experiment(32)
        self.assertTrue(result["copy_bound_2n"])
        self.assertEqual(result["appends"], 32)

    def test_s4_fingerprint_candidates_are_exactly_verified(self):
        result = fingerprint_duplicate_experiment(
            ["alpha item", "alpha item", "beta item", "gamma item"], bits=2
        )
        self.assertIn((0, 1), result["exact_duplicates"])
        self.assertTrue(all(
            (not row["exact_match"]) or
            row["index_a"] != row["index_b"]
            for row in result["candidates"]
        ))
        self.assertGreaterEqual(result["naive_pairwise_comparisons"], result["candidate_comparisons"])

    def test_s5_optimization_keeps_same_results(self):
        result = profile_optimization(FIXTURE, "laptop", repetitions=3)
        self.assertTrue(result["same_results"])
        self.assertEqual(result["baseline_matches"], result["optimized_matches"])

    def test_s6_scan_and_index_are_equivalent(self):
        result = compare_access_models(FIXTURE, price_limit=60000)
        self.assertTrue(result["scan_index_equivalent"])

    def test_search_filters_and_ranks(self):
        result = search_products(FIXTURE, "laptop programming", 60000, "Electronics/Computers", True, "Keyword", 10)
        self.assertEqual({p["id"] for p in result}, {1, 5})

    def test_approximate_unique_counter_is_non_negative(self):
        self.assertGreaterEqual(approximate_unique_count(["a", "b", "a"]), 0)

if __name__ == "__main__":
    unittest.main()
