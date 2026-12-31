import hashlib
import json
import os
import re
import time
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy.special import softmax

from ml.src.features import counts, tfidf
from ml.src.text import prepare, phone_review_text
from ml.src.review import review_reasons, MESSAGES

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
        if not texts:
            return []
        texts = list(texts)
        start = time.perf_counter()
        prepared = [prepare(t) for t in texts]
        matrix = tfidf(counts([v[0] for v in prepared]), self.idf)
        prob = softmax(matrix @ self.weights.T + self.bias, axis=1)
        results = []
        for original, (text, lang, script), p in zip(texts, prepared, prob):
            label = self.meta["labels"][p.argmax()]
            reasons = review_reasons(
                text,
                lang,
                script,
                float(p.max()),
                self.meta["threshold"],
                cue_text=phone_review_text(original) if script == "mixed" else None,
            )
            results.append(
                dict(
                    label=label,
                    confidence=float(p.max()),
                    probabilities=dict(zip(self.meta["labels"], map(float, p))),
                    status="NEEDS_REVIEW" if reasons else "PREDICTED",
                    review_reasons=reasons,
                    review_messages=[MESSAGES[code] for code in reasons],
                    language=lang,
                    script=script,
                    model_version=self.meta["version"],
                    processing_time_ms=round(
                        (time.perf_counter() - start) * 1000 / len(texts), 2
                    ),
                )
            )
        return results


@lru_cache(maxsize=4)
def predictor(version=None):
    directory = Path(os.environ.get("MODEL_DIR", ROOT / "ml/release"))
    if version:
        if not re.fullmatch(r"usi-cpu-v[0-9]{3}", version):
            raise ValueError("Invalid model version")
        current = json.loads((directory / "model.json").read_text())
        if current["version"] != version:
            directory = ROOT / "ml/archive" / version
    result = Predictor(directory)
    if version and result.meta["version"] != version:
        raise ValueError("Model version mismatch")
    return result
