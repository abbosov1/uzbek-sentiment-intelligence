"""Train comparable baselines, then fit the CPU service model on a larger cohort."""

import time

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC

from ml.src.evaluation import ROOT, DATA, cohort, targets, metrics, save, hashfile
from ml.src.features import counts, tfidf, LABELS
from ml.src.service_examples import examples

TRAIN = 9000
VAL = 3000
TEST = 3000
RELEASE_TRAIN = 150000


def fit(size, release=False):
    rows = cohort("train", size)
    validation = cohort("validation", VAL)
    testing = cohort("test", TEST)
    start = time.monotonic()
    augment = []
    if release:
        occupied = {
            r["text_normalized"].casefold().rstrip(".!?")
            for r in rows + validation + testing
        }
        augment = [
            (t, l) for t, l in examples() if t.casefold().rstrip(".!?") not in occupied
        ]
    train_counts = counts(
        [r["text_normalized"] for r in rows] + [t for t, _ in augment]
    )
    idf = (
        np.log(
            (train_counts.shape[0] + 1)
            / (np.bincount(train_counts.indices, minlength=train_counts.shape[1]) + 1)
        ).astype(np.float32)
        + 1
    )
    x = tfidf(train_counts, idf)
    del train_counts
    y = np.concatenate(
        [targets(rows), np.array([LABELS.index(l) for _, l in augment], dtype=int)]
    )
    v = tfidf(counts([r["text_normalized"] for r in validation]), idf)
    t = tfidf(counts([r["text_normalized"] for r in testing]), idf)
    vy, ty = targets(validation), targets(testing)
    report = {}
    if not release:
        majority = np.tile(np.bincount(y, minlength=3) / len(y), (len(ty), 1))
        report["majority"] = {
            "validation_macro_f1": metrics(vy, majority[: len(vy)], validation)[
                "macro_f1"
            ],
            "test": metrics(ty, majority, testing),
            "train_n": size,
        }
    options = {
        "logistic": LogisticRegression(
            C=5, max_iter=250, solver="liblinear", random_state=42
        ),
        "svm": LinearSVC(C=1, dual="auto", random_state=42),
    }
    if not release:
        options["multinomial_nb"] = MultinomialNB(alpha=0.05)
    candidates = []
    for name, model in options.items():
        print("Training", name, len(y), flush=True)
        tick = time.monotonic()
        model.fit(
            x, y, sample_weight=np.r_[np.ones(len(rows)), np.full(len(augment), 6.0)]
        )
        scores = (
            model.decision_function
            if name != "multinomial_nb"
            else model.predict_log_proba
        )
        calibration = LogisticRegression(max_iter=300, random_state=42).fit(
            scores(v[::2]), vy[::2]
        )
        pv = calibration.predict_proba(scores(v[1::2]))
        valid = metrics(vy[1::2], pv, validation[1::2])
        report[name] = {
            "train_n": len(y),
            "validation_macro_f1": valid["macro_f1"],
            "train_seconds": round(time.monotonic() - tick, 2),
            "validation_n": len(pv),
            "test": metrics(ty, calibration.predict_proba(scores(t)), testing),
        }
        if release:
            candidates.append((valid["macro_f1"], name, model, calibration, pv))
    if release:
        score, name, model, calibration, pv = max(candidates, key=lambda item: item[0])
        matrix = (calibration.coef_ @ model.coef_).astype(np.float32)
        bias = (calibration.coef_ @ model.intercept_ + calibration.intercept_).astype(
            np.float32
        )
        confidence = pv.max(axis=1)
        threshold = 0.9
        for cut in np.arange(0.5, 0.91, 0.025):
            take = confidence >= cut
            if (
                take.sum() >= 100
                and (pv.argmax(1)[take] == vy[1::2][take]).mean() >= 0.85
            ):
                threshold = float(cut)
                break
        dest = ROOT / "ml/release"
        np.savez_compressed(dest / "weights.npz", weights=matrix, bias=bias, idf=idf)
        save(
            dest / "model.json",
            {
                "version": "usi-cpu-v001",
                "family": "TF-IDF + " + name,
                "labels": LABELS,
                "dataset": "dataset_v001",
                "weights_sha256": hashfile(dest / "weights.npz"),
                "threshold": round(threshold, 3),
                "validation_macro_f1": score,
                "test": report[name]["test"],
                "train_n": len(y),
                "authored_augmentation": len(augment),
                "test_sha256": hashfile(DATA / "test.parquet"),
                "preprocessing": "NFC + context apostrophe + Fitrat v001",
            },
        )
    save(
        ROOT
        / "ml/reports"
        / ("release-comparison.json" if release else "classical-benchmark.json"),
        report,
    )
    print(round(time.monotonic() - start, 1), "seconds", flush=True)


if __name__ == "__main__":
    fit(TRAIN)
    fit(RELEASE_TRAIN, True)
