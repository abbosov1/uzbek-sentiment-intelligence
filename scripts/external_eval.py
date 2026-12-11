"""External sentence-level proxy from unanimous human aspect annotations."""

import csv
import hashlib
import json
import urllib.request
from bisect import bisect_left
from collections import defaultdict, Counter

import numpy as np
import pyarrow.parquet as pq
from rapidfuzz.distance import Levenshtein

from ml.src.evaluation import ROOT, DATA, hashfile, metrics, save, targets
from ml.src.features import LABELS
from ml.src.inference import predictor
from ml.src.text import prepare
from ml.src.normalization import script_of

EXT = {
    "uzmed": (
        "UzMedSentiment.tsv",
        "https://elsevier.digitalcommonsdata.com/public-files/datasets/6yrswp74pd/files/f5c0ae36-6cd7-490a-82de-73815a27e056/file_downloaded",
        "121527febb8a24d0674ff031f81485fc6afd8bca82efd09cbec5474f73272466",
    ),
    "uzabsa": (
        "uzabsa.jsonl",
        "https://huggingface.co/datasets/Sanatbek/aspect-based-sentiment-analysis-uzbek/resolve/b51e5f24d3a0cdfee6b0ba3fb8a0af179cbb696d/aspect-based-sentiment-analysis-uzbek.jsonl",
        "d8ff0d7996d3d04ec2679d06f30760f6ade8474fd6dc0dbc5996c86fafcf2f72",
    ),
}
DOMAIN = {"uzmed": "med", "uzabsa": "restaurant"}


def inputs(source, path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        if source == "uzmed":
            for r in csv.DictReader(stream, delimiter="\t"):
                yield r["id"], r["text"], {r["sentiment"].strip().upper()}
        else:
            for line in stream:
                r = json.loads(line)
                labels = {
                    a["polarity"].lower()
                    for a in r["aspect_terms"] + r["aspect_categories"]
                }
                yield (
                    r["sentence_id"],
                    r["text"],
                    {
                        {"positive": "POS", "negative": "NEG", "neutral": "NEU"}.get(
                            s, "MIX"
                        )
                        for s in labels
                    },
                )


def run():
    gold = ROOT / "ml/data/gold"
    gold.mkdir(exist_ok=True, parents=True)
    reference = set()
    for b in pq.ParquetFile(DATA / "cleaned.parquet").iter_batches(
        columns=["text_normalized"]
    ):
        reference.update(t.casefold() for t in b.column(0).to_pylist())
    ordered = sorted(reference)
    rev = sorted(t[::-1] for t in reference)
    external = {}
    reasons = Counter()
    for source, (file, url, sha) in EXT.items():
        path = gold / file
        if not path.exists():
            with urllib.request.urlopen(url, timeout=90) as resp:
                path.write_bytes(resp.read())
        if hashfile(path) != sha:
            raise ValueError(file + " checksum")
        for rid, text, labels in inputs(source, path):
            key = prepare(text)[0].casefold()
            rec = external.setdefault(
                key,
                dict(
                    source=source,
                    domain=DOMAIN[source],
                    record_id=source + ":" + rid,
                    text=text,
                    script=script_of(text),
                    labels=set(),
                ),
            )
            rec["labels"].update(labels)
    buckets = defaultdict(list)
    for key, r in external.items():
        labels = r.pop("labels")
        if len(labels) != 1 or not labels.issubset(LABELS):
            reasons["non_unanimous"] += 1
            continue
        if key in reference:
            reasons["exact_overlap"] += 1
            continue
        nearby = False
        for val, keys in ((key, ordered), (key[::-1], rev)):
            pos = bisect_left(keys, val)
            if any(
                Levenshtein.normalized_similarity(val, x, score_cutoff=0.90) >= 0.90
                for x in keys[max(0, pos - 4) : pos + 4]
            ):
                nearby = True
                break
        if nearby:
            reasons["near_overlap"] += 1
            continue
        r["sentiment_label"] = labels.pop()
        buckets[r["source"], r["sentiment_label"]].append(r)
    for item in buckets.values():
        item.sort(key=lambda r: hashlib.sha256(r["record_id"].encode()).digest())
    cohort = []
    while len(cohort) < 1800 and any(buckets.values()):
        for key in sorted(buckets):
            if buckets[key] and len(cohort) < 1800:
                cohort.append(buckets[key].pop())
    import pyarrow as pa

    pq.write_table(
        pa.Table.from_pylist(cohort), gold / "external-v001.parquet", compression="zstd"
    )
    model = predictor()
    probs = []
    for i in range(0, len(cohort), 64):
        batch = cohort[i : i + 64]
        probs.extend(
            [
                [r["probabilities"][l] for l in LABELS]
                for r in model.predict([r["text"] for r in batch])
            ]
        )
    save(
        ROOT / "ml/reports/external-evaluation.json",
        dict(
            protocol="unanimous human aspect annotations, balanced external proxy",
            model=model.meta["version"],
            sources={s: d[2] for s, d in EXT.items()},
            removed=dict(reasons),
            gold_sha256=hashfile(gold / "external-v001.parquet"),
            total=len(cohort),
            distribution=dict(Counter(r["sentiment_label"] for r in cohort)),
            test=metrics(targets(cohort), np.array(probs), cohort),
        ),
    )


if __name__ == "__main__":
    run()
