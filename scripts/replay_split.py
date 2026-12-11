"""Reconstruct the previous notebook's row selection and measure train/test overlap."""

import json

import pandas as pd
from sklearn.model_selection import train_test_split

from ml.src.corpus import RATINGS
from ml.src.normalization import normalize
from scripts.fetch_sources import ROOT, SOURCES, checked_path, verify


def replay():
    source = checked_path("uzum")
    verify(source, SOURCES["uzum"])
    frame = pd.read_parquet(source)
    polarity = frame.rating.map(RATINGS)
    selected = pd.concat(
        [
            frame.loc[polarity == label].sample(n=8000, random_state=42)
            for label in ("POS", "NEG")
        ]
    )
    selected = selected.sample(frac=1, random_state=42)
    selected["label"] = selected.rating.map(RATINGS).map({"NEG": 0, "POS": 1})
    train, test = train_test_split(
        selected, test_size=0.2, random_state=42, stratify=selected.label
    )
    train_keys = {normalize(text).casefold() for text in train.normalized_review_text}
    test_keys = test.normalized_review_text.map(lambda text: normalize(text).casefold())
    return {
        "previous_notebooks_revision": "ed82e07814a2a4881626ef20c20e9a5ca8de5c91",
        "source_sha256": SOURCES["uzum"]["sha256"],
        "seed": 42,
        "train_rows": len(train),
        "test_rows": len(test),
        "distinct_shared_keys": len(train_keys.intersection(test_keys)),
        "test_rows_matching_train_original": int(
            test.normalized_review_text.isin(train.normalized_review_text).sum()
        ),
        "test_rows_matching_train_key": int(test_keys.isin(train_keys).sum()),
    }


if __name__ == "__main__":
    path = ROOT / "ml/reports/previous-split.json"
    path.write_text(json.dumps(replay(), indent=2) + "\n")
    print(path.relative_to(ROOT))
