import hashlib
import json
import os
import time
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy.special import softmax

from ml.src.features import counts, tfidf
from ml.src.text import prepare

ROOT = Path(__file__).resolve().parents[2]


class Predictor:
    def __init__(self, directory):
        self.meta = json.loads((directory / "model.json").read_text())
        path = directory / "weights.npz"
        with path.open("rb") as stream:
            if (
                hashlib.file_digest(stream, "sha256").hexdigest()
                != self.meta["weights_sha256"]
            ):
                raise ValueError("Model checksum mismatch")
        with np.load(path, allow_pickle=False) as weights:
            self.idf, self.weights, self.bias = (
                weights[k] for k in ("idf", "weights", "bias")
            )
        self.predict(["Yaxshi"])

    def predict(self, texts):
        start = time.perf_counter()
        prepared = [prepare(t) for t in texts]
        matrix = tfidf(counts([v[0] for v in prepared]), self.idf)
        prob = softmax(matrix @ self.weights.T + self.bias, axis=1)
        results = []
        for (_, lang, script), p in zip(prepared, prob):
            label = self.meta["labels"][p.argmax()]
            review = (
                p.max() < self.meta["threshold"]
                or lang == "ru"
                or script == "undetermined"
            )
            results.append(
                dict(
                    label=label,
                    confidence=float(p.max()),
                    probabilities=dict(zip(self.meta["labels"], map(float, p))),
                    status="NEEDS_REVIEW" if review else "PREDICTED",
                    language=lang,
                    script=script,
                    model_version=self.meta["version"],
                    processing_time_ms=round(
                        (time.perf_counter() - start) * 1000 / len(texts), 2
                    ),
                )
            )
        return results


@lru_cache(maxsize=1)
def predictor():
    return Predictor(Path(os.environ.get("MODEL_DIR", ROOT / "ml/release")))
