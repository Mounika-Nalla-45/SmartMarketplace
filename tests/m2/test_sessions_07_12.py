import random
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from modules.m2.session_07.range_structures import FenwickTree, LazySegmentTree
from modules.m2.session_08.persistent_catalogue import PersistentRangeSum
from modules.m2.session_09.suffix_array import DescriptionSuffixIndex, build_lcp, build_suffix_array, dc3_guided_trace
from modules.m2.session_10.suffix_automaton import MultiDocumentAutomata, SuffixAutomaton
from modules.m2.session_11.category_trees import DynamicCategoryForest, HeavyLightDecomposition
from modules.m2.session_12.offline_queries import SqrtDistinctIndex, mo_distinct_counts, naive_distinct_counts
import database

class M2SessionTests(unittest.TestCase):
    def test_s7_fenwick_and_segment_tree_match_naive_randomly(self):
        rng = random.Random(19)
        values = [rng.randint(0, 20) for _ in range(40)]
        fenwick, segment = FenwickTree(values), LazySegmentTree(values)
        for _ in range(100):
            left = rng.randrange(len(values) + 1)
            right = rng.randrange(left, len(values) + 1)
            self.assertEqual(fenwick.range_sum(left, right), sum(values[left:right]))
            self.assertEqual(segment.range_sum(left, right), sum(values[left:right]))
            if left < right:
                delta = rng.randint(-2, 5)
                segment.range_add(left, right, delta)
                for index in range(left, right):
                    values[index] += delta
                    fenwick.add(index, delta)
        self.assertEqual(segment.range_sum(0, len(values)), sum(values))

    def test_s7_empty_and_boundary_ranges(self):
        tree = FenwickTree([])
        self.assertEqual(tree.range_sum(0, 0), 0)
        lazy = LazySegmentTree([])
        self.assertEqual(lazy.range_sum(0, 0), 0)
        lazy.range_add(0, 0, 7)
        with self.assertRaises(IndexError):
            tree.range_sum(0, 1)

    def test_s8_old_versions_remain_unchanged(self):
        persistent = PersistentRangeSum([2, 4, 6, 8])
        v1 = persistent.update(0, 1, 10)
        v2 = persistent.update(v1, 3, 1)
        self.assertEqual(persistent.range_sum(0, 0, 4), 20)
        self.assertEqual(persistent.range_sum(v1, 0, 4), 26)
        self.assertEqual(persistent.range_sum(v2, 0, 4), 19)
        self.assertEqual(persistent.version_count(), 3)

    def test_s8_path_copying_uses_less_nodes_than_full_copy_after_update(self):
        persistent = PersistentRangeSum(list(range(64)))
        persistent.update(0, 3, 99)
        self.assertLess(persistent.nodes_created, 2 * 127)

    def test_s9_suffix_array_and_lcp(self):
        text = "banana"
        suffix_array = build_suffix_array(text)
        expected = sorted(range(len(text)), key=lambda i: text[i:])
        self.assertEqual(suffix_array, expected)
        lcp = build_lcp(text, suffix_array)
        self.assertEqual(len(lcp), len(text))
        self.assertEqual(max(lcp), 3)

    def test_s9_document_boundaries_and_absent_substring(self):
        index = DescriptionSuffixIndex(["wireless mouse", "keyboard compact"])
        self.assertEqual(index.find("less m"), [0])
        self.assertEqual(index.find("ousekey"), [])
        self.assertEqual(index.find("not-present"), [])
        self.assertEqual(len(dc3_guided_trace("banana")), 4)

    def test_s10_suffix_automaton_matches_direct_search(self):
        text = "mississippi"
        automaton = SuffixAutomaton(text)
        for pattern in ["issi", "miss", "sip", "xyz", "ppi", ""]:
            self.assertEqual(automaton.contains(pattern), pattern in text)
        self.assertGreater(automaton.state_count(), len(text))

    def test_s10_multi_document_mapping(self):
        automata = MultiDocumentAutomata(["red laptop", "blue keyboard"])
        self.assertEqual(automata.find("laptop"), [0])
        self.assertEqual(automata.find("board"), [1])

    def test_s11_hld_matches_naive_path_sum(self):
        adjacency = {"root": ["a", "b"], "a": ["root", "c"], "b": ["root"], "c": ["a"]}
        values = {"root": 1, "a": 2, "b": 3, "c": 4}
        hld = HeavyLightDecomposition(adjacency, values, "root")
        self.assertEqual(hld.path_sum("c", "b"), 10)
        self.assertEqual(hld.path_sum("c", "b"), hld.naive_path_sum("c", "b"))

    def test_s11_dynamic_move_and_cycle_rejection(self):
        forest = DynamicCategoryForest({"root": None, "a": "root", "b": "root", "c": "a"})
        forest.move("c", "b")
        self.assertEqual(forest.path_to_root("c"), ["c", "b", "root"])
        with self.assertRaises(ValueError):
            forest.move("root", "c")

    def test_s12_mo_matches_naive_and_tracks_movements(self):
        values = [1, 2, 1, 3, 2, 4, 1, 5]
        queries = [(0, 4), (2, 7), (0, 8), (4, 4)]
        actual, movements = mo_distinct_counts(values, queries)
        self.assertEqual(actual, naive_distinct_counts(values, queries))
        self.assertGreaterEqual(movements, 0)

    def test_s12_sorted_block_matches_naive(self):
        values = [1, 2, 1, 3, 2, 4, 1, 5, 3, 4]
        index = SqrtDistinctIndex(values)
        for left in range(len(values) + 1):
            for right in range(left, len(values) + 1):
                self.assertEqual(index.distinct_count(left, right), len(set(values[left:right])))

    def test_s7_database_range_update_persists_history_and_versions(self):
        with tempfile.TemporaryDirectory() as directory:
            test_db = Path(directory) / "test_marketplace.db"
            with patch.object(database, "DB_PATH", test_db):
                database.init_db()
                before = database.get_products()[:3]
                ids = [row["id"] for row in before]
                changed = database.update_stock_range(ids, 2)
                after = [row for row in database.get_products() if row["id"] in ids]
                history = database.get_history()
                self.assertEqual(changed, 3)
                self.assertEqual([row["stock"] for row in after], [row["stock"] + 2 for row in before])
                self.assertEqual([row["version"] for row in after], [row["version"] + 1 for row in before])
                self.assertGreaterEqual(len(history), 3)
                with self.assertRaises(ValueError):
                    database.update_stock_range(ids, -10000)

if __name__ == "__main__":
    unittest.main()
