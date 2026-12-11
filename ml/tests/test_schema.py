import json
import unittest

from jsonschema import Draft202012Validator

from scripts.fetch_sources import ROOT, SOURCES


class RecordSchema(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        schema = json.loads((ROOT / "ml/configs/record.schema.json").read_text())
        Draft202012Validator.check_schema(schema)
        cls.validator = Draft202012Validator(
            schema, format_checker=Draft202012Validator.FORMAT_CHECKER
        )

    def record(self, **changes):
        return {
            "record_id": "18170e18-930f-5c9c-ada9-d52da056fed5",
            "source": "uzum",
            "source_revision": SOURCES["uzum"]["revision"],
            "source_row_id": "1",
            "text_original": "Yaxshi!",
            "text_normalized": "Yaxshi!",
            "source_label": "fair",
            "sentiment_label": None,
            "domain": "e-commerce",
            "language": "uz",
            "script": "latin",
            "labeling_method": "rating",
            "label_confidence": None,
            "group_id": "fixture",
            "is_duplicate": False,
            "review_status": "pending",
            "split": None,
            "license": "MIT (dataset card)",
            "created_at": "2026-12-11T00:00:00Z",
            **changes,
        }

    def test_fair_needs_human_label(self):
        self.validator.validate(self.record())
        self.assertFalse(self.validator.is_valid(self.record(sentiment_label="NEU")))
        self.validator.validate(
            self.record(
                sentiment_label="POS",
                labeling_method="human",
                review_status="eligible",
                split="test",
            )
        )

    def test_existing_mixed_cannot_be_remapped_or_split(self):
        row = self.record(
            source="uzedsa",
            source_revision=SOURCES["uzedsa"]["revision"],
            domain="service",
            source_label="MIX",
            sentiment_label="MIX",
            labeling_method="existing",
            review_status="excluded",
            license="CC-BY-4.0",
        )
        self.validator.validate(row)
        for changes in (
            {"sentiment_label": "NEU"},
            {"split": "train"},
            {"review_status": "eligible"},
        ):
            self.assertFalse(self.validator.is_valid(row | changes))

    def test_split_admission(self):
        row = self.record(
            source_label="good",
            sentiment_label="POS",
            review_status="eligible",
            split="train",
        )
        self.validator.validate(row)
        for changes in (
            {"is_duplicate": True},
            {"review_status": "pending"},
            {"text_normalized": " "},
            {"sentiment_label": "NEG"},
            {"label_confidence": 1.01},
        ):
            self.assertFalse(self.validator.is_valid(row | changes))
