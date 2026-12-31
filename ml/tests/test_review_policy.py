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

    def test_phone_mask_does_not_hide_cyrillic_cue_in_local_review(self):
        # Existing model; no new examples added to training.
        from ml.src.text import prepare
        phone = "+998 00 000 00 00"
        targets = (
            ("Мен мамнун эмасман.", "negation"),
            ("Хизматни ёқтирмадим.", "negation"),
            ("Хизмат яхши эмас.", "negation"),
            ("Хизмат ёмон, лекин тўлов осон.", "contrast"),
        )
        texts = [t + " " + phone for t, _ in targets] + [
            "Хизмат жуда яхши. " + phone,
            "Хизмат яхши эмас. PDF " + phone,
            "Хизмат яхши эмас. test@example.invalid " + phone,
            "Хизмат яхши эмас. [telefon] " + phone,
            "Men mamnun emasman. " + phone,
            "Хизмат йўқ. " + phone,
            "Хизмат яхши эмас. 123",
        ]
        model = predictor("usi-cpu-v002")
        with patch("ml.src.inference.phone_review_text", return_value=None):
            before = model.predict(texts)
        after = model.predict(texts)
        recovered = 0
        for i, (old, new) in enumerate(zip(before, after)):
            for field in ("label", "confidence", "probabilities", "language", "script", "model_version"):
                self.assertEqual(old[field], new[field], (texts[i], field))
            self.assertEqual(old["status"], new["status"], texts[i])
            self.assertTrue(set(old["review_reasons"]) <= set(new["review_reasons"]), texts[i])
            if i < len(targets):
                cue = targets[i][1]
                self.assertEqual(prepare(texts[i])[2], "mixed")
                self.assertIn("mixed_script", new["review_reasons"])
                phone_free = model.predict([targets[i][0]])[0]
                if cue in phone_free["review_reasons"] and cue not in old["review_reasons"]:
                    self.assertIn(cue, new["review_reasons"])
                    recovered += 1
                else:
                    self.assertEqual(old["review_reasons"], new["review_reasons"])
            else:
                self.assertEqual(old["review_reasons"], new["review_reasons"])
        self.assertGreater(recovered, 0, "actual Fitrat route must demonstrate a recovered cue")
        print(f"Local v002 actual model: {recovered}/{len(targets)} specific cues recovered; generic mixed review and all raw predictions retained.")
