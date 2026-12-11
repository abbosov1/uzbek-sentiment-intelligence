"""Read the two pinned source schemas without modifying their fields."""

import csv
from dataclasses import dataclass

import pyarrow.parquet as pq

from scripts.fetch_sources import SOURCES, checked_path, verify

RATINGS = {
    "excellent": "POS",
    "good": "POS",
    "fair": None,
    "poor": "NEG",
    "very poor": "NEG",
}
POLARITY = {"POS", "NEG", "NEU", "MIX"}


@dataclass(frozen=True, slots=True)
class Row:
    source_id: str
    text: str | None
    label: str
    domain: str


def mapped_label(source, label):
    if source == "uzum":
        return RATINGS[label]
    if label not in POLARITY:
        raise ValueError(f"Unknown polarity {label!r}")
    return label


def rows(source):
    path = checked_path(source)
    verify(path, SOURCES[source])
    if source == "uzedsa":
        with path.open(encoding="utf-8-sig", newline="") as stream:
            for item in csv.DictReader(stream, delimiter="\t"):
                if None in item or any(value is None for value in item.values()):
                    raise ValueError("Malformed UzEDSA row")
                yield Row(
                    item["№"], item["Text_uz (izoh)"], item["Polarity"], item["Domain"]
                )
    else:
        index = 0
        for batch in pq.ParquetFile(path).iter_batches(
            columns=["normalized_review_text", "rating"]
        ):
            for item in batch.to_pylist():
                index += 1
                yield Row(
                    str(index),
                    item["normalized_review_text"],
                    item["rating"],
                    "e-commerce",
                )
