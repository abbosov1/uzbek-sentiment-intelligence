"""Authored serving regressions, not an independent sentiment benchmark."""
import re
import unittest
from unittest.mock import patch

from ml.src.inference import predictor
from ml.src.review import review_reasons

LEGACY = re.compile(r"\b(?:emas(?:man|miz)?|\w*(?:madim|madi|maydi|magan))\b", re.I)
CASES = (
    "Xizmat sifati yo‘q.",
    "Mahsulot yo'q.",
    "Хизмат йўқ.",
    "Siz avvalgidek yaxshi emassiz.",
    "Gap yo‘q, juda yaxshi!",
)


class ReviewPolicy(unittest.TestCase):
    def test_explicit_negation_forms(self):
        for text in ("yo'q", "yo‘q", "yo’q", "yoʻq", "yoʼq", "yo`q", "ЙЎҚ", "emassan", "emassiz"):
            with self.subTest(text=text):
                self.assertIn("negation", review_reasons(text, "uz", "latin", .99, .5))
        for text in ("yoqimli", "yoq", "yo'qotdim", "xizmat yaxshi"):
            self.assertNotIn("negation", review_reasons(text, "uz", "latin", .99, .5))

    def test_release_predictions_unchanged_but_review_flagged(self):
        model = predictor("usi-cpu-v002")
        with patch("ml.src.review.NEGATION", LEGACY):
            before = model.predict(CASES)
        after = model.predict(CASES)
        for text, old, new in zip(CASES, before, after):
            with self.subTest(text=text):
                self.assertNotIn("negation", old["review_reasons"])
                self.assertIn("negation", new["review_reasons"])
                self.assertEqual(new["status"], "NEEDS_REVIEW")
                self.assertEqual(old["label"], new["label"])
                self.assertEqual(old["probabilities"], new["probabilities"])
                print(f"{text}: {old['label']} {old['confidence']:.3f}; {old['status']} -> {new['status']}; negation reason added")
