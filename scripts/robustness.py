"""Small authored diagnostic cases and warm single-process CPU timings for the released model."""

import platform
import time
import numpy as np
from sklearn.metrics import f1_score
from ml.src.evaluation import ROOT, save
from ml.src.inference import predictor

# Every item is ordered NEG, NEU, POS. These checks illustrate behavior and are independent of the external benchmark.
CASES = {
    "latin": [
        "Oyoq kiyimning tagi bir kunda ajraldi.",
        "Filial dushanba kuni ishlaydi.",
        "Buyurtma tez keldi, rahmat.",
    ],
    "cyrillic": [
        "Оёқ кийимнинг таги бир кунда ажралди.",
        "Филиал душанба куни ишлайди.",
        "Буюртма тез келди, раҳмат.",
    ],
    "apostrophe": [
        "Koʼnglim qoldi.",
        "Do'kon soat sakkizda ochiladi.",
        "Zo‘r sifat, ko‘nglim to‘q.",
    ],
    "informal": ["umuman yoqmadi brat", "zakaz qachon keladi", "zor chiqibdi gap yoq"],
    "mixed": [
        "Доставка yana kechikdi.",
        "Заказ qachon keladi?",
        "Качество juda yaxshi ekan!",
    ],
    "short": ["Yoqmadi", "Qachon?", "Mazali"],
    "negation": [
        "Taomni yoqtirmadim.",
        "Bugun do‘kon ochiq emas.",
        "Bu gal yomon emas ekan.",
    ],
    "sarcasm": [
        "Ajoyib xizmat, atigi uch soat navbatda turdim!",
        "Navbat uch soat davom etdi.",
        "Nihoyat navbat qisqardi, bundan xursandman.",
    ],
    "emoji": ["Singan holda keldi 😡", "Qachon ochiladi? 🕒", "Juda sifatli 😍"],
    "typo": ["Bir kunda buzldi.", "Zakaz qacon keladi?", "Juda yahshi, mazzali ekan."],
}


def run():
    model = predictor()
    expected = ["NEG", "NEU", "POS"]
    scores = {}
    samples = []
    for key, texts in CASES.items():
        out = model.predict(texts)
        preds = [r["label"] for r in out]
        scores[key] = {
            "n": len(out),
            "correct": sum(a == b for a, b in zip(preds, expected)),
            "macro_f1": float(
                f1_score(
                    expected, preds, labels=expected, average="macro", zero_division=0
                )
            ),
            "needs_review": sum(r["status"] == "NEEDS_REVIEW" for r in out),
            "cases": [
                {"text": t, "expected": e, "predicted": q}
                for t, e, q in zip(texts, expected, preds)
            ],
        }
        samples.extend(texts)
    ms = []
    for _ in range(5):
        for t in samples:
            start = time.perf_counter()
            model.predict([t])
            ms.append((time.perf_counter() - start) * 1000)
    batch = samples * 10
    start = time.perf_counter()
    model.predict(batch)
    latency = {
        "samples": len(ms),
        "p50_ms": round(float(np.percentile(ms, 50)), 3),
        "p95_ms": round(float(np.percentile(ms, 95)), 3),
        "batch_rows": len(batch),
        "batch_rows_per_second": round(len(batch) / (time.perf_counter() - start), 1),
        "protocol": "CPU, warm inference including text preprocessing, excluding HTTP and database",
        "architecture": platform.machine(),
    }
    save(
        ROOT / "ml/reports/robustness.json",
        {
            "model": model.meta["version"],
            "protocol": "30 authored diagnostic inputs, 3 per category; illustrative only",
            "categories": scores,
            "latency": latency,
        },
    )
    print(latency)


if __name__ == "__main__":
    run()
