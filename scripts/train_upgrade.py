"""Select a larger CPU model on validation, then measure locked test cohorts once."""

import gc
import time

import numpy as np
from scipy.sparse import vstack
from scipy.special import softmax
from sklearn.linear_model import LogisticRegression

from ml.src.evaluation import ROOT, DATA, cohort, targets, metrics, save, hashfile
from ml.src.features import counts, tfidf, LABELS
from ml.src.normalization import normalize
from ml.src.service_examples import examples
from ml.src.inference import Predictor


def run():
    destination = ROOT / "ml/artifacts/usi-cpu-v002"
    destination.mkdir(parents=True, exist_ok=True)
    train = cohort("train", 400000)
    validation = cohort("validation", 3000)
    # Reserve all internal held-out texts when filtering authored training examples.
    heldout = {
        r["text_normalized"].casefold().rstrip(".!?")
        for split in ("validation", "test")
        for r in cohort(split, 100000)
    }
    occupied = heldout | {r["text_normalized"].casefold().rstrip(".!?") for r in train}
    authored = [
        (normalize(t), label)
        for t, label in examples()
        if normalize(t).casefold().rstrip(".!?") not in occupied
    ]
    texts = [r["text_normalized"] for r in train] + [t for t, _ in authored]
    y = np.concatenate([targets(train), [LABELS.index(l) for _, l in authored]])
    print("Preparing", len(texts), "training inputs", flush=True)
    chunks = [counts(texts[i : i + 8000]) for i in range(0, len(texts), 8000)]
    matrix = vstack(chunks, format="csr")
    del chunks, texts
    gc.collect()
    idf = (
        np.log(
            (len(y) + 1) / (np.bincount(matrix.indices, minlength=matrix.shape[1]) + 1)
        )
        + 1
    ).astype(np.float32)
    x = tfidf(matrix, idf)
    del matrix
    gc.collect()
    v = tfidf(counts([r["text_normalized"] for r in validation]), idf)
    vy = targets(validation)
    sample_weight = np.r_[np.ones(len(train)), np.full(len(authored), 6.0)]
    best = None
    report = {
        "protocol": "Selection uses validation[1::2] only, calibration uses validation[::2]. Fixed C=5. Test evaluated once after selection.",
        "candidates": {},
    }
    for weighting in (None, "balanced"):
        tick = time.monotonic()
        name = "unweighted" if weighting is None else weighting
        model = LogisticRegression(
            C=5,
            max_iter=250,
            solver="liblinear",
            random_state=42,
            class_weight=weighting,
        )
        model.fit(x, y, sample_weight=sample_weight)
        calibration = LogisticRegression(max_iter=300, random_state=42).fit(
            model.decision_function(v[::2]), vy[::2]
        )
        weights = (calibration.coef_ @ model.coef_).astype(np.float32)
        bias = (calibration.coef_ @ model.intercept_ + calibration.intercept_).astype(
            np.float32
        )
        prob = softmax(v[1::2] @ weights.T + bias, axis=1)
        score = metrics(vy[1::2], prob, validation[1::2])
        report["candidates"][name] = {
            "validation": score,
            "seconds": round(time.monotonic() - tick, 2),
        }
        print(name, score["macro_f1"], flush=True)
        if best is None or score["macro_f1"] > best[0]:
            best = (score["macro_f1"], name, weights, bias, prob)
    del x
    gc.collect()
    score, name, weights, bias, prob = best
    old = Predictor(ROOT / "ml/archive/usi-cpu-v001")
    previous = softmax(
        tfidf(counts([r["text_normalized"] for r in validation[1::2]]), old.idf)
        @ old.weights.T
        + old.bias,
        axis=1,
    )
    report["previous_validation"] = metrics(vy[1::2], previous, validation[1::2])
    report["selected"] = name
    report["promotable"] = score > report["previous_validation"]["macro_f1"]
    np.savez_compressed(
        destination / "weights.npz", weights=weights, bias=bias, idf=idf
    )
    test = cohort("test", 3000)
    test_prob = softmax(
        tfidf(counts([r["text_normalized"] for r in test]), idf) @ weights.T + bias,
        axis=1,
    )
    test_metrics = metrics(targets(test), test_prob, test)
    threshold = old.meta["threshold"]
    save(
        destination / "model.json",
        {
            "version": "usi-cpu-v002",
            "family": "TF-IDF + logistic",
            "labels": LABELS,
            "dataset": "dataset_v001",
            "weights_sha256": hashfile(destination / "weights.npz"),
            "threshold": threshold,
            "validation_macro_f1": score,
            "test": test_metrics,
            "train_n": len(y),
            "authored_augmentation": len(authored),
            "test_sha256": hashfile(DATA / "test.parquet"),
            "preprocessing": old.meta["preprocessing"],
            "class_weight": name,
            "selection": "validation-only comparison with v001",
        },
    )
    report["selected_test"] = test_metrics
    save(ROOT / "ml/reports/upgrade-comparison.json", report)
    print(
        "Promotable:",
        report["promotable"],
        "test macro F1:",
        test_metrics["macro_f1"],
        flush=True,
    )


if __name__ == "__main__":
    run()
