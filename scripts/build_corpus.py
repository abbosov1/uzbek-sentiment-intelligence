"""Build source-traceable v001 records, leakage groups and blind review candidates."""

import hashlib
import json
import tempfile
import uuid
from collections import Counter, defaultdict
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
from rapidfuzz.distance import Levenshtein

from ml.src.corpus import mapped_label, rows
from ml.src.text import prepare
from scripts.fetch_sources import ROOT, SOURCES

VERSION = "dataset_v001"
FIELDS = pa.schema(
    [
        ("record_id", pa.string()),
        ("source", pa.string()),
        ("source_revision", pa.string()),
        ("source_row_id", pa.string()),
        ("text_original", pa.string()),
        ("text_normalized", pa.string()),
        ("source_label", pa.string()),
        ("sentiment_label", pa.string()),
        ("domain", pa.string()),
        ("language", pa.string()),
        ("script", pa.string()),
        ("labeling_method", pa.string()),
        ("label_confidence", pa.float32()),
        ("license", pa.string()),
        ("created_at", pa.string()),
    ]
)
LABELED = pa.schema(
    list(FIELDS)
    + [(k, pa.string()) for k in ("group_id", "review_status", "split", "reason")]
    + [("is_duplicate", pa.bool_())]
)


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def checksum(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def build():
    dest = ROOT / "ml/data/processed" / VERSION
    dest.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=dest) as temp:
        stage = Path(temp)
        parents = {}
        masks = defaultdict(int)
        counts = Counter()
        bits = {"POS": 1, "NEG": 2, "NEU": 4, "MIX": 8}
        with pq.ParquetWriter(
            stage / "cleaned.parquet", FIELDS, compression="zstd"
        ) as writer:
            buf = []
            for source, spec in SOURCES.items():
                print("Preparing", source, flush=True)
                prefix = f"https://huggingface.co/{spec['repo']}/resolve/{spec['revision']}/{spec['file']}#row="
                for row in rows(source):
                    original = row.text or ""
                    clean, lang, script = prepare(original)
                    key = clean.casefold()
                    parents.setdefault(key, key)
                    label = mapped_label(source, row.label)
                    masks[key] |= bits.get(label, 0)
                    buf.append(
                        dict(
                            record_id=str(
                                uuid.uuid5(uuid.NAMESPACE_URL, prefix + row.source_id)
                            ),
                            source=source,
                            source_revision=spec["revision"],
                            source_row_id=row.source_id,
                            text_original=original,
                            text_normalized=clean,
                            source_label=row.label,
                            sentiment_label=label,
                            domain=row.domain,
                            language=lang,
                            script=script,
                            labeling_method="rating"
                            if source == "uzum"
                            else "existing",
                            label_confidence=None,
                            license=spec["license"],
                            created_at="2026-12-11T00:00:00Z",
                        )
                    )
                    if len(buf) >= 4096:
                        writer.write_table(pa.Table.from_pylist(buf, schema=FIELDS))
                        buf.clear()
            if buf:
                writer.write_table(pa.Table.from_pylist(buf, schema=FIELDS))

        def root(k):
            while parents[k] != k:
                parents[k] = parents[parents[k]]
                k = parents[k]
            return k

        keys = [k for k in parents if len(k) >= 20]
        for reverse in (False, True):
            keys.sort(key=(lambda k: k[::-1]) if reverse else None)
            for a, b in zip(keys, keys[1:]):
                if Levenshtein.normalized_similarity(a, b, score_cutoff=0.9) >= 0.9:
                    x, y = root(a), root(b)
                    if x != y:
                        parents[max(x, y)] = min(x, y)
        group_masks = defaultdict(int)
        for k in parents:
            group_masks[root(k)] |= masks[k]
        seen = set()
        cohort = defaultdict(list)
        reserved = []
        split_groups = defaultdict(set)
        with pq.ParquetWriter(
            stage / "labeled.parquet", LABELED, compression="zstd"
        ) as writer:
            for batch in pq.ParquetFile(stage / "cleaned.parquet").iter_batches(
                batch_size=4096
            ):
                buf = []
                for row in batch.to_pylist():
                    text = row["text_normalized"]
                    group = root(text.casefold())
                    gid = digest(group)
                    m = group_masks[group]
                    label = row["sentiment_label"]
                    duplicate = gid in seen
                    split = None
                    if not label:
                        reason = "rating_review"
                    elif label == "MIX":
                        reason = "mixed"
                    elif m.bit_count() > 1:
                        reason = "label_conflict"
                    elif len(text) > 5000 or not any(c.isalpha() for c in text):
                        reason = "insufficient_text"
                    elif "[telefon]" in text or "[email]" in text:
                        reason = "pii_review"
                    elif row["language"] == "ru":
                        reason = "language_review"
                    elif duplicate:
                        reason = "duplicate"
                    else:
                        reason = "eligible"
                    if reason == "eligible":
                        seen.add(gid)
                        bucket = int(gid[:8], 16) % 100
                        split = (
                            "train"
                            if bucket < 80
                            else "validation"
                            if bucket < 90
                            else "test"
                        )
                        split_groups[split].add(gid)
                        compact = {
                            k: row[k]
                            for k in (
                                "record_id",
                                "text_normalized",
                                "source",
                                "domain",
                                "sentiment_label",
                                "script",
                            )
                        }
                        compact.update(split=split, group_id=gid)
                        cohort[split].append(compact)
                    counts[reason] += 1
                    row.update(
                        group_id=gid,
                        split=split,
                        is_duplicate=duplicate,
                        reason=reason,
                        review_status="eligible"
                        if split
                        else "pending"
                        if reason.endswith("review") or reason == "label_conflict"
                        else "excluded",
                    )
                    buf.append(row)
                writer.write_table(pa.Table.from_pylist(buf, schema=LABELED))
        for a, b in (
            ("train", "test"),
            ("validation", "test"),
            ("train", "validation"),
        ):
            if split_groups[a] & split_groups[b]:
                raise ValueError("Group leakage")
        dist = {}
        for split, items in cohort.items():
            items.sort(key=lambda r: r["record_id"])
            if split == "test":
                # Draw across source, domain and class before seeing model results.
                strata = defaultdict(list)
                for item in items:
                    strata[
                        (item["source"], item["domain"], item["sentiment_label"])
                    ].append(item)
                while len(reserved) < 1800 and any(strata.values()):
                    for key in sorted(strata):
                        if strata[key] and len(reserved) < 1800:
                            reserved.append(strata[key].pop())
                gold_ids = {r["record_id"] for r in reserved}
                items = [r for r in items if r["record_id"] not in gold_ids]
            dist[split] = dict(Counter(i["sentiment_label"] for i in items))
            pq.write_table(
                pa.Table.from_pylist(items),
                stage / f"{split}.parquet",
                compression="zstd",
            )
        pq.write_table(
            pa.Table.from_pylist(
                [
                    {
                        k: r[k]
                        for k in ("record_id", "text_normalized", "domain", "script")
                    }
                    for r in reserved
                ]
            ),
            stage / "blind-review.parquet",
            compression="zstd",
        )
        manifest = {
            "version": VERSION,
            "source_hashes": {s: v["sha256"] for s, v in SOURCES.items()},
            "split_counts": dist,
            "dispositions": dict(counts),
            "reserved_for_human_review": len(reserved),
            "cross_split_shared_groups": 0,
            "files": {p.name: checksum(p) for p in sorted(stage.glob("*.parquet"))},
        }
        for path in stage.iterdir():
            path.replace(dest / path.name)
        manifest_path = ROOT / "ml/reports/dataset-v001.json"
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
        print(json.dumps(dist), flush=True)


if __name__ == "__main__":
    build()
