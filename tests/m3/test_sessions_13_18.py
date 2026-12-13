import random
import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch
import database
from collections import Counter

from modules.m3.session_13.bloom_filters import BloomFilter, CountingBloomFilter, ScalableBloomFilter, evaluate_bloom
from modules.m3.session_14.hyperloglog import HyperLogLog
from modules.m3.session_15.count_min_sketch import CountMinSketch
from modules.m3.session_16.tdigest import TDigest, exact_quantile
from modules.m3.session_17.near_duplicates import MinHashLSH, evaluate_duplicate_methods, hamming_distance, jaccard, shingles, simhash
from modules.m3.session_18.heavy_hitters import MisraGries, SpaceSaving, compare_heavy_hitters

class M3SessionTests(unittest.TestCase):
    def test_s13_bloom_no_false_negatives_and_measures_false_positives(self):
        inserted=[f"p{i}" for i in range(500)]; absent=[f"x{i}" for i in range(1000)]
        result=evaluate_bloom(inserted,absent,500,.01)
        self.assertEqual(result["false_negatives"],0)
        self.assertGreaterEqual(result["false_positives"],0)
        self.assertGreater(result["memory_bytes"],0)
    def test_s13_counting_bloom_deletion(self):
        f=CountingBloomFilter(20,.01); f.add("a"); f.add("b")
        self.assertTrue(f.might_contain("a")); f.remove("a")
        self.assertFalse(f.might_contain("a"))
        with self.assertRaises(ValueError): f.remove("missing")
    def test_s13_scalable_filter_grows(self):
        f=ScalableBloomFilter(5,.02)
        for i in range(30): f.add(i)
        self.assertGreater(len(f.filters),1)
        self.assertTrue(all(f.might_contain(i) for i in range(30)))
    def test_s14_hll_repeated_and_distinct(self):
        h=HyperLogLog(10)
        for i in range(10000): h.add(i%2000)
        self.assertLess(abs(h.estimate()-2000)/2000,.15)
    def test_s14_hll_merge_matches_union_estimate(self):
        a,b=HyperLogLog(10),HyperLogLog(10)
        for i in range(1000):a.add(i)
        for i in range(500,1500):b.add(i)
        a.merge(b)
        self.assertLess(abs(a.estimate()-1500)/1500,.15)
    def test_s14_rejects_precision_mismatch(self):
        with self.assertRaises(ValueError): HyperLogLog(4).merge(HyperLogLog(5))
    def test_s15_cms_never_underestimates(self):
        stream=["laptop"]*100+["mouse"]*30+[f"q{i}" for i in range(40)]
        cms=CountMinSketch(.05,.01); exact=Counter(stream)
        for x in stream:cms.update(x)
        for x,c in exact.items():self.assertGreaterEqual(cms.estimate(x),c)
    def test_s15_search_query_text_is_persisted_with_backward_compatible_schema(self):
        with tempfile.TemporaryDirectory() as directory:
            db_path=Path(directory)/"marketplace.db"
            with patch.object(database,"DB_PATH",db_path):
                # Create a pre-M3 events table, then verify init_db migrates it.
                import sqlite3
                con = sqlite3.connect(db_path)
                try:
                    con.execute("""
                    CREATE TABLE events (
                    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_id INTEGER,
                    event_type TEXT NOT NULL,
                    anonymous_user_id TEXT NOT NULL,
                    occurred_at TEXT NOT NULL)""")
                    con.commit()
                finally:
                    con.close()
                database.init_db()
                database.add_event(None,"search","test-visitor",query_text="wireless laptop")
                saved=database.get_events()
                self.assertEqual(saved[0]["query_text"],"wireless laptop")

    def test_s15_cms_rejects_negative_updates(self):
        with self.assertRaises(ValueError):CountMinSketch().update("x",-1)
    def test_s16_tdigest_quantiles_are_close_on_ordered_fixture(self):
        values=list(range(1000)); d=TDigest(100)
        for x in values:d.update(x)
        self.assertLess(abs(d.quantile(.5)-exact_quantile(values,.5)),30)
        self.assertLess(abs(d.quantile(.95)-exact_quantile(values,.95)),50)
    def test_s16_empty_and_invalid_quantile(self):
        d=TDigest(); self.assertIsNone(d.quantile(.5))
        with self.assertRaises(ValueError):d.quantile(1.1)
    def test_s17_shingles_and_jaccard(self):
        a=shingles("wireless gaming mouse",2); b=shingles("wireless gaming mouse pad",2)
        self.assertGreater(jaccard(a,b),.3)
    def test_s17_lsh_generates_duplicate_candidate(self):
        docs=["wireless gaming mouse with optical sensor", "wireless gaming mouse with optical sensors", "steel water bottle"]
        pairs=MinHashLSH(64,16).candidates(docs)
        self.assertIn((0,1),pairs)
    def test_s17_similarity_report_includes_precision_recall(self):
        docs=["red wireless mouse ergonomic", "red wireless mouse ergonomics", "blue ceramic cup"]
        result=evaluate_duplicate_methods(docs,[1,1,2],.3)
        self.assertIn("precision",result["verified_candidates"])
        self.assertIn("recall",result["verified_candidates"])
    def test_s17_simhash_distance(self):
        self.assertEqual(hamming_distance(0b1010,0b1001),2)
        self.assertLessEqual(hamming_distance(simhash("wireless mouse"),simhash("wireless mice")),32)
    def test_s18_misra_gries_retains_true_heavy_hitter(self):
        stream=["A"]*100+["B"]*50+[f"x{i}" for i in range(100)]
        mg=MisraGries(5)
        for x in stream:mg.update(x)
        self.assertIn("A",mg.candidates())
        self.assertLessEqual(len(mg.candidates()),4)
    def test_s18_space_saving_contains_heavy_hitters(self):
        stream=["A"]*100+["B"]*60+["C"]*40+[f"x{i}" for i in range(50)]
        ss=SpaceSaving(4)
        for x in stream:ss.update(x)
        self.assertIn("A",ss.candidates())
        for item,(lo,hi) in ss.error_bounds().items():self.assertLessEqual(lo,hi)
    def test_s18_compare_reports_exact_reference(self):
        result=compare_heavy_hitters(["a"]*20+["b"]*10+["c"]*5,3)
        self.assertEqual(result["exact_top_k"][0],{"item":"a","count":20})

if __name__=="__main__":unittest.main()
