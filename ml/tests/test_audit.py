import tempfile
import unittest
from pathlib import Path

from ml.src.corpus import mapped_label
from ml.src.normalization import MARKS, normalize, script_of
from scripts.audit import near_candidates, quantiles
from scripts.fetch_sources import verify


class CorpusContract(unittest.TestCase):
    def test_polarity_policy(self):
        self.assertIsNone(mapped_label("uzum", "fair"))
        self.assertEqual(mapped_label("uzedsa", "MIX"), "MIX")
        self.assertEqual(mapped_label("uzum", "poor"), "NEG")
        self.assertEqual(mapped_label("uzum", "excellent"), "POS")
        with self.assertRaises(KeyError):
            mapped_label("uzum", "unknown")
        with self.assertRaises(ValueError):
            mapped_label("uzedsa", "")

    def test_spelling_and_context(self):
        for mark in MARKS:
            self.assertEqual(
                normalize(f"  O{mark}zbek  ma{mark}no!!! 😍"), "O‘zbek ma’no!!! 😍"
            )
        text = "‘Yomon emas’ degan gap."
        self.assertEqual(normalize(text), text)

    def test_script_is_independent_of_language(self):
        self.assertEqual(script_of("Очень хорошо"), "cyrillic")
        self.assertEqual(script_of("Качество yaxshi"), "mixed")
        self.assertEqual(script_of("😍!!!"), "undetermined")
        self.assertEqual(script_of("zo‘r"), "latin")

    def test_rank_and_near_duplicate_units(self):
        self.assertEqual(
            quantiles({1: 9, 10: 1}), {"p50": 1, "p90": 1, "p99": 10, "p100": 10}
        )
        counts = near_candidates({"yetkazib berish yaxshi"}, {"yetkazib berish yahshi"})
        self.assertEqual(counts["pairs"], 1)
        self.assertEqual(counts["cross_source"], 1)

    def test_snapshot_tampering(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder) / "input"
            p.write_bytes(b"x")
            with self.assertRaises(ValueError):
                verify(p, {"bytes": 1, "sha256": "0" * 64})
