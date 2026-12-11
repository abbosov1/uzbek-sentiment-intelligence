import hashlib
import json
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
)

from ml.src.features import LABELS

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "ml/data/processed/dataset_v001"


def cohort(split, size):
    table = pq.read_table(DATA / f"{split}.parquet")
    # Record UUID ordering is stable and independent of class and source ordering.
    return table.slice(0, min(size, len(table))).to_pylist()


def targets(rows):
    return np.array([LABELS.index(r["sentiment_label"]) for r in rows])


def metrics(y, probs, rows):
    pred = probs.argmax(axis=1)
    conf = probs.max(axis=1)
    ece = 0.0
    for lo in np.arange(10) / 10:
        mask = (conf >= lo) & ((conf < lo + 0.1) if lo < 0.9 else (conf <= 1))
        if mask.any():
            ece += mask.mean() * abs(conf[mask].mean() - (pred[mask] == y[mask]).mean())

    def slices(key):
        return {
            g: {
                "n": len(idx),
                "accuracy": float((pred[idx] == y[idx]).mean()),
                "macro_f1": float(
                    f1_score(
                        y[idx],
                        pred[idx],
                        average="macro",
                        labels=[0, 1, 2],
                        zero_division=0,
                    )
                ),
            }
            for g in sorted({r[key] for r in rows})
            if (idx := [i for i, r in enumerate(rows) if r[key] == g])
        }

    return dict(
        n=len(y),
        accuracy=float(accuracy_score(y, pred)),
        balanced_accuracy=float(balanced_accuracy_score(y, pred)),
        macro_f1=float(f1_score(y, pred, average="macro")),
        ece=float(ece),
        brier=float(np.square(probs - np.eye(3)[y]).sum(1).mean()),
        confusion=confusion_matrix(y, pred, labels=[0, 1, 2]).tolist(),
        class_report=classification_report(
            y,
            pred,
            labels=[0, 1, 2],
            target_names=LABELS,
            output_dict=True,
            zero_division=0,
        ),
        by_source=slices("source"),
        by_domain=slices("domain"),
        by_script=slices("script"),
        examples_of_errors=[
            {
                "record_id": rows[i]["record_id"],
                "expected": LABELS[y[i]],
                "predicted": LABELS[pred[i]],
            }
            for i in np.flatnonzero(pred != y)[:25]
        ],
    )


def hashfile(path):
    with open(path, "rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(
        json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    )
    tmp.replace(path)
