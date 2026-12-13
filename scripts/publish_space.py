"""Package the free Static Space. Only the explicitly listed public assets are copied."""

import argparse
import hashlib
import json
import shutil
from pathlib import Path
from urllib.parse import urlparse

import numpy as np
from ml.src.review import MESSAGES

ROOT = Path(__file__).resolve().parents[1]


def package(full_url=None):
    if full_url and (
        urlparse(full_url).scheme != "https" or not urlparse(full_url).hostname
    ):
        raise ValueError("PUBLIC_APP_URL must be an HTTPS URL")
    src = ROOT / "infrastructure/space"
    out = ROOT / ".cache/public-space"
    out.mkdir(parents=True, exist_ok=True)
    for name in ("index.html", "demo.js", "worker.js"):
        shutil.copyfile(src / name, out / name)
    shutil.copyfile(ROOT / "frontend/app/globals.css", out / "style.css")
    shutil.copyfile(ROOT / "frontend/public/namuna.csv", out / "namuna.csv")
    shutil.copyfile(
        src / "node_modules/exceljs/dist/exceljs.min.js", out / "exceljs.min.js"
    )
    shutil.copyfile(src / "node_modules/exceljs/LICENSE", out / "EXCELJS-LICENSE.txt")
    notices = src / "node_modules/exceljs/dist/exceljs.min.js.LICENSE.txt"
    if notices.exists():
        shutil.copyfile(notices, out / "exceljs.min.js.LICENSE.txt")
    with np.load(ROOT / "ml/release/weights.npz") as w:
        np.concatenate([w["idf"], w["weights"].ravel(), w["bias"]]).astype(
            "<f4"
        ).tofile(out / "coefficients.bin")
    meta = json.loads((ROOT / "ml/release/model.json").read_text())
    gold = json.loads((ROOT / "ml/reports/external-evaluation.json").read_text())
    summary = {
        k: meta[k] for k in ("version", "family", "threshold", "dataset", "train_n")
    }
    summary.update(
        test={k: meta["test"][k] for k in ("n", "macro_f1", "accuracy")},
        external_n=gold["total"],
        external_f1=gold["test"]["macro_f1"],
        coefficients_sha256=hashlib.sha256(
            (out / "coefficients.bin").read_bytes()
        ).hexdigest(),
        full_url=full_url,
        review_messages=MESSAGES,
    )
    (out / "model.json").write_text(json.dumps(summary, ensure_ascii=False))
    (out / "README.md").write_text("""---
title: Uzbek Sentiment Intelligence
emoji: 💬
colorFrom: indigo
colorTo: blue
sdk: static
app_file: index.html
pinned: false
---

# Uzbek Sentiment Intelligence

On-device three-class sentiment inference for Uzbek customer feedback. This static research demo supports Latin and Cyrillic text and CSV/XLSX import and export. Individual texts and files are processed inside a browser worker. The full FastAPI application additionally provides accounts, persistent workspaces, history and asynchronous jobs.

The model uses word/character TF-IDF and calibrated linear scores. Uzbek Cyrillic is transliterated locally. The browser uses script routing, while the server also runs Fitrat language identification. Sarcasm, mixed opinions and unfamiliar domains may need human review. Measured internal and external results are shown in the app.

Training sources: [UzEDSA, Botir Elov and Ruhillo Alaev, CC BY 4.0](https://huggingface.co/datasets/uznlp-uz/UzEDSA) and [Uzum dataset, Riskaliev Murad, MIT in the dataset card](https://huggingface.co/datasets/risqaliyevds/uzbek-sentiment-analysis), plus authored service-language contrasts. Processing includes normalization, conflict exclusion, duplicate grouping and train-only feature estimation. Original source reviews are omitted from this distribution.

Independent evaluation uses unanimous human aspect labels from [UzABSA](https://aclanthology.org/2024.sigul-1.47/) and [UzMedSentiment v2](https://doi.org/10.17632/6yrswp74pd.2). Metrics describe a sentence-level proxy. Excel support uses ExcelJS by Guyon Roche and contributors under MIT.
""")
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--full-url")
    p.add_argument("--publish", action="store_true")
    p.add_argument("--repo", default="abbosov/uzbek-sentiment-intelligence")
    a = p.parse_args()
    folder = package(a.full_url)
    if a.publish:
        from huggingface_hub import HfApi

        paths = [
            "README.md",
            "index.html",
            "demo.js",
            "worker.js",
            "style.css",
            "namuna.csv",
            "exceljs.min.js",
            "EXCELJS-LICENSE.txt",
            "exceljs.min.js.LICENSE.txt",
            "model.json",
            "coefficients.bin",
        ]
        print(
            HfApi().upload_folder(
                repo_id=a.repo,
                repo_type="space",
                folder_path=folder,
                allow_patterns=paths,
                commit_message="Deploy verified Uzbek sentiment analyzer",
            )
        )
    else:
        print(folder)
