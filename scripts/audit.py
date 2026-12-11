"""Profile every source row. Persist only aggregate statistics in Git."""

import csv
import io
import json
import random
import re
from collections import Counter, defaultdict
from itertools import pairwise

from rapidfuzz.distance import Levenshtein

from ml.src.corpus import mapped_label, rows
from ml.src.normalization import normalize, script_of
from scripts.fetch_sources import ROOT, SOURCES

EMAIL = re.compile(r"\b[\w.+-]+@[\w.-]+\.\w{2,}\b")
PHONE = re.compile(r"\+998(?:[\s()-]*\d){9}(?!\d)")
REVIEW_PER_STRATUM = 8


def quantiles(counts):
    ordered = sorted(counts.items())
    result = {}
    for percentile in (50, 90, 99, 100):
        rank = (sum(counts.values()) * percentile + 99) // 100
        total = 0
        for length, freq in ordered:
            total += freq
            if total >= rank:
                result[f"p{percentile}"] = length
                break
    return result


def profile(source):
    labels, domains, scripts, lengths = (
        Counter(),
        defaultdict(Counter),
        Counter(),
        Counter(),
    )
    flags, raw, normalized = Counter(), Counter(), defaultdict(Counter)
    ids = set()
    samples = defaultdict(list)
    nonempty = Counter()
    rng = random.Random(42)
    for row in rows(source):
        mapped_label(
            source, row.label
        )  # Reject unexpected labels even for empty reviews.
        labels[row.label] += 1
        domains[row.domain][row.label] += 1
        if row.source_id in ids:
            raise ValueError(f"Repeated source ID in {source}: {row.source_id}")
        ids.add(row.source_id)
        text = row.text or ""
        clean = normalize(text)
        key = clean.casefold()
        flags["null_text"] += row.text is None
        flags["empty_or_whitespace"] += not key
        if not key:
            continue
        scripts[script_of(clean)] += 1
        lengths[len(clean)] += 1
        raw[text] += 1
        normalized[key][row.label] += 1
        flags["one_to_three_chars"] += len(clean) <= 3
        flags["no_letters_or_digits"] += not any(c.isalnum() for c in clean)
        flags["replacement_char"] += "\ufffd" in text
        flags["pii_pattern_email_or_uz_phone"] += bool(
            EMAIL.search(clean) or PHONE.search(clean)
        )
        # Reservoir draws among nonempty rows, independently by rating/polarity.
        nonempty[row.label] += 1
        sample = samples[row.label]
        if len(sample) < REVIEW_PER_STRATUM:
            sample.append(row)
        else:
            position = rng.randrange(nonempty[row.label])
            if position < REVIEW_PER_STRATUM:
                sample[position] = row
    conflicts = [group for group in normalized.values() if len(group) > 1]
    opposing = []
    for group in conflicts:
        polarities = {mapped_label(source, label) for label in group}
        polarities.discard(None)
        if len(polarities) > 1:
            opposing.append(group)
    summary = {
        "sha256": SOURCES[source]["sha256"],
        "rows": sum(labels.values()),
        "source_labels": labels,
        "domains_by_label": domains,
        "scripts_nonempty": scripts,
        "chars_nonempty": quantiles(lengths),
        "quality_flags": flags,
        "distinct_original_nonempty": len(raw),
        "distinct_keys_nonempty": len(normalized),
        "extra_original_duplicates": sum(raw.values()) - len(raw),
        "extra_key_duplicates": sum(raw.values()) - len(normalized),
        "conflicting_source_label_groups": len(conflicts),
        "rows_in_conflicting_source_groups": sum(
            sum(group.values()) for group in conflicts
        ),
        "conflicting_mapped_groups": len(opposing),
        "rows_in_conflicting_mapped_groups": sum(
            sum(group.values()) for group in opposing
        ),
    }
    return summary, normalized, samples


def near_candidates(first, second):
    # A cheap, deliberately bounded screen. Each pair represents two distinct keys.
    keys = sorted(key for key in first | second if len(key) >= 20)
    counts = Counter()
    for left, right in pairwise(keys):
        if Levenshtein.normalized_similarity(left, right, score_cutoff=0.90) >= 0.90:
            counts["pairs"] += 1
            counts["within_uzedsa"] += left in first and right in first
            counts["within_uzum"] += left in second and right in second
            counts["cross_source"] += (left in first and right in second) or (
                left in second and right in first
            )
    return counts


def main():
    output, groups = {}, {}
    review_dir = ROOT / "ml/data/interim"
    review_dir.mkdir(parents=True, exist_ok=True)
    sample_csv = io.StringIO(newline="")
    writer = csv.writer(sample_csv)
    writer.writerow(["source", "source_id", "domain", "source_label", "text"])
    for source in SOURCES:
        output[source], groups[source], samples = profile(source)
        for label in sorted(samples):
            for row in samples[label]:
                writer.writerow([source, row.source_id, row.domain, label, row.text])
    first, second = groups["uzedsa"], groups["uzum"]
    overlap = first.keys() & second.keys()
    output["combined"] = {
        "shared_keys": len(overlap),
        "rows_with_shared_key": {
            s: sum(sum(groups[s][k].values()) for k in overlap) for s in SOURCES
        },
        "distinct_nonempty_keys": len(first) + len(second) - len(overlap),
        "near_duplicate_candidates": near_candidates(first.keys(), second.keys()),
    }
    path = ROOT / "ml/reports/corpus-profile.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    (review_dir / "screening-sample.csv").write_bytes(
        sample_csv.getvalue().encode("utf-8")
    )
    path.write_text(
        json.dumps(output, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    )
    print(path.relative_to(ROOT))


if __name__ == "__main__":
    main()
