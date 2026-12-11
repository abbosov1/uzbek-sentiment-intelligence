"""Exercise Fitrat and the pretrained fast tokenizer on authored diagnostic texts."""

import json
from importlib.metadata import version

from fitrat import LanguageDetector, Transliterator, WritingType, word_tokenize
from tokenizers import Tokenizer

from ml.src.normalization import MARKS, normalize, script_of
from scripts.fetch_sources import ROOT, fetch_file

CASES = {
    "latin": "Mahsulot sifati zo‘r!",
    "cyrillic": "Маҳсулот сифати зўр!",
    "mixed": "Качество juda yaxshi",
    "russian": "Плохое качество, не советую.",
    "emoji": "😍!!!",
    "negation": "Yo‘q, yaxshi emas!!! 😕",
    "uppercase": "GAZ",
    "lowercase": "gaz",
    **{f"apostrophe_U+{ord(mark):04X}": f"Judayam zo{mark}r!" for mark in MARKS},
}


def run():
    model = json.loads((ROOT / "ml/configs/tokenizer.json").read_text())
    tokenizer = Tokenizer.from_file(
        str(fetch_file(model, ROOT / ".cache/tahrirchi-tokenizer.json"))
    )
    detector = LanguageDetector()
    converter = Transliterator(to=WritingType.LAT)
    records = {}
    for name, original in CASES.items():
        script = script_of(original)
        detected = detector.predict(original)[0]
        text = normalize(original)
        if script == "cyrillic" and detected == "__label__uz_cyr":
            text = normalize(converter.convert(text))
        records[name] = {
            "original": original,
            "script": script,
            "fitrat_label": detected,
            "prepared": text,
            "fitrat_words": word_tokenize(text),
            "raw_ids": tokenizer.encode(original, add_special_tokens=False).ids,
            "prepared_ids": tokenizer.encode(text, add_special_tokens=False).ids,
        }
    checks = {
        "cyrillic_matches_latin": records["cyrillic"]["prepared_ids"]
        == records["latin"]["prepared_ids"],
        "all_apostrophes_agree": len(
            {
                tuple(row["prepared_ids"])
                for name, row in records.items()
                if name.startswith("apostrophe_")
            }
        )
        == 1,
        "case_distinguished": records["uppercase"]["prepared_ids"]
        != records["lowercase"]["prepared_ids"],
        "mixed_and_russian_preserved": all(
            records[name]["prepared"] == CASES[name] for name in ("mixed", "russian")
        ),
        "negation_punctuation_emoji_preserved": records["negation"]["prepared"]
        == CASES["negation"],
    }
    if not all(checks.values()):
        raise ValueError(f"Tokenizer integration regression: {checks}")
    return {
        "tokenizer_revision": model["revision"],
        "fitrat": version("fitrat"),
        "tokenizers": version("tokenizers"),
        "checks": checks,
        "examples": records,
    }


if __name__ == "__main__":
    path = ROOT / "ml/reports/tokenizer-probe.json"
    path.write_text(json.dumps(run(), ensure_ascii=False, indent=2) + "\n")
    print(path.relative_to(ROOT))
