"""Fine-tune the top encoder blocks and a three-class head on a shared cohort."""

import argparse
import random
import time

import numpy as np
import torch
from sklearn.linear_model import LogisticRegression
from tokenizers import Tokenizer
from transformers import AutoModelForSequenceClassification

from ml.src.evaluation import ROOT, cohort, metrics, save, targets

BASES = {
    "tahrirchi": (
        "tahrirchi/tahrirchi-bert-base",
        "e9961825524fe3dfc2b7e73612a4f6c3b1cf0251",
    ),
    "xlmr": ("FacebookAI/xlm-roberta-base", "e73636d4f797dec63c3081bb6ed5c7b0bb3f2089"),
    "mbert": (
        "google-bert/bert-base-multilingual-cased",
        "3f076fdb1ab68d5b2880cb87a0886f315b8146f8",
    ),
}


def train(name):
    torch.manual_seed(42)
    np.random.seed(42)
    random.seed(42)
    path = ROOT / "ml/artifacts/base" / name
    path.mkdir(exist_ok=True, parents=True)
    if not (path / "model.safetensors").exists():
        from huggingface_hub import snapshot_download

        repo, rev = BASES[name]
        snapshot_download(
            repo,
            revision=rev,
            local_dir=path,
            allow_patterns=["config.json", "model.safetensors", "tokenizer.json"],
        )
    tok = Tokenizer.from_file(str(path / "tokenizer.json"))
    tok.enable_truncation(max_length=96)
    pad = tok.token_to_id("[PAD]") if name == "mbert" else tok.token_to_id("<pad>")
    model = AutoModelForSequenceClassification.from_pretrained(path, num_labels=3)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model.base_model.requires_grad_(False)
    for block in model.base_model.encoder.layer[-3:]:
        block.requires_grad_(True)
    if getattr(model.base_model, "pooler", None):
        model.base_model.pooler.requires_grad_(True)
    model.to(device)
    optimizer = torch.optim.AdamW(
        (p for p in model.parameters() if p.requires_grad), lr=4e-5
    )
    pack = {}
    for split, n in (("train", 9000), ("validation", 3000), ("test", 3000)):
        records = cohort(split, n)
        pack[split] = (
            records,
            [v.ids for v in tok.encode_batch([r["text_normalized"] for r in records])],
            targets(records),
        )

    def run(split, training):
        records, tokens, labels = pack[split]
        order = np.arange(len(records))
        if training:
            np.random.shuffle(order)
        result = np.empty((len(order), 3), np.float32)
        model.train(training)
        for offset in range(0, len(order), 16):
            ids = order[offset : offset + 16]
            batch = [tokens[i] for i in ids]
            data = torch.tensor(
                [x + [pad] * (max(map(len, batch)) - len(x)) for x in batch],
                device=device,
            )
            mask = torch.tensor(
                [[1] * len(x) + [0] * (data.shape[1] - len(x)) for x in batch],
                device=device,
            )
            with (
                torch.set_grad_enabled(training),
                torch.autocast(
                    device_type=device, dtype=torch.bfloat16, enabled=device == "cuda"
                ),
            ):
                out = model(input_ids=data, attention_mask=mask).logits
                if training:
                    loss = torch.nn.functional.cross_entropy(
                        out, torch.tensor(labels[ids], device=device)
                    )
            if training:
                optimizer.zero_grad(set_to_none=True)
                loss.backward()
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                optimizer.step()
            result[ids] = out.detach().float().cpu().numpy()
        return result

    start = time.monotonic()
    for epoch in range(2):
        run("train", True)
        print(
            name,
            "epoch",
            epoch + 1,
            "seconds",
            round(time.monotonic() - start),
            flush=True,
        )
    val = run("validation", False)
    valrows, _, vy = pack["validation"]
    cal = LogisticRegression(max_iter=300, random_state=42).fit(val[::2], vy[::2])
    score = metrics(vy[1::2], cal.predict_proba(val[1::2]), valrows[1::2])["macro_f1"]
    testrows, _, ty = pack["test"]
    test = metrics(ty, cal.predict_proba(run("test", False)), testrows)
    dest = ROOT / "ml/artifacts" / ("usi-" + name + "-v001")
    model.save_pretrained(dest)
    tok.save(str(dest / "tokenizer.json"))
    save(
        dest / "calibration.json",
        dict(
            coef=cal.coef_.tolist(),
            intercept=cal.intercept_.tolist(),
            labels=["NEG", "NEU", "POS"],
        ),
    )
    info = dict(
        base=BASES[name],
        model=name,
        train_n=9000,
        epochs=2,
        seed=42,
        batch_size=16,
        trainable_encoder_layers=3,
        max_length=96,
        lr=4e-5,
        device=torch.cuda.get_device_name() if device == "cuda" else "cpu",
        validation_macro_f1=score,
        test=test,
        seconds=round(time.monotonic() - start, 2),
    )
    save(ROOT / "ml/reports" / (name + "-benchmark.json"), info)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("name", choices=BASES)
    train(parser.parse_args().name)
