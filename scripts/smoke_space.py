"""Compare public browser predictions with the Python release and round-trip both file formats."""

import argparse
import csv
import io
import os
from pathlib import Path
from openpyxl import Workbook, load_workbook
from playwright.sync_api import expect, sync_playwright
from ml.src.inference import predictor

ROOT = Path(__file__).resolve().parents[1]


def run(url):
    sample = ROOT / "frontend/public/namuna.csv"
    with sample.open(encoding="utf-8") as f:
        texts = [row["matn"] for row in csv.DictReader(f)] + [
            "Хизмат жуда яхши экан.",
            "Бу маҳсулот ёмон.",
        ]
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.getenv("CHROME_BIN") or None)
        page = browser.new_page()
        page.goto(url, timeout=90000)
        for text, server in zip(texts, predictor().predict(texts)):
            client = page.evaluate('(text)=>request("single",{text})', text)
            assert server["label"] == client["label"]
            assert abs(server["confidence"] - client["confidence"]) < 1e-5
        page.locator("#text").fill(texts[0])
        page.locator("#go").click()
        expect(page.locator("#result .badge")).to_have_text("Ijobiy")
        workbook = Workbook()
        workbook.active.append(["matn"])
        for t in texts[:12]:
            workbook.active.append([t])
        stream = io.BytesIO()
        workbook.save(stream)
        xlsx = {
            "name": "tekshiruv.xlsx",
            "mimeType": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            "buffer": stream.getvalue(),
        }
        for source in (sample, xlsx):
            page.locator("#file").set_input_files(source)
            expect(page.locator("#status")).to_have_text(
                "12 qator tayyor.", timeout=60000
            )
            page.locator("#batch").click()
            expect(page.locator("#preview tr")).to_have_count(13)
            for fmt in ["csv", "xlsx"]:
                with page.expect_download(timeout=60000) as dl:
                    page.locator("#" + fmt).click()
                path = dl.value.path()
                if fmt == "xlsx":
                    with open(path, "rb") as f:
                        assert (
                            len(list(load_workbook(f, read_only=True).active.values))
                            == 13
                        )
                else:
                    with open(path, encoding="utf-8-sig") as f:
                        assert len(list(csv.reader(f))) == 13
        for csv_text, expected in [
            ('matn\n""', [""]),
            (
                'matn,id\n"Yaxshi, qulay",1\n"Yomon\njuda",2',
                ["Yaxshi, qulay", "Yomon\njuda"],
            ),
            ('"sharh, izoh";id\n"zo‘r";1', ["zo‘r"]),
            ('matn\nU "yaxshi" dedi', ['U "yaxshi" dedi']),
        ]:
            parsed = page.evaluate(
                """async raw=>{
                const file=new File([raw],"edge.csv",{type:"text/csv"});
                const data=await request("load",{file});
                return request("batch",{column:data.columns[0]});
            }""",
                csv_text,
            )
            assert [row[1] for row in parsed["preview"]] == expected
        review = page.evaluate(
            '(text)=>request("single",{text})', "Sifati yaxshi lekin narxi qimmat."
        )
        assert review["status"] == "NEEDS_REVIEW"
        assert review["review_messages"]
        big = {
            "name": "large.csv",
            "mimeType": "text/csv",
            "buffer": ("matn\n" + "Sifatli mahsulot.\n" * 5000).encode(),
        }
        page.locator("#file").set_input_files(big)
        expect(page.locator("#status")).to_have_text(
            "5000 qator tayyor.", timeout=60000
        )
        page.locator("#batch").click()
        page.locator("#cancel").click()
        expect(page.locator("#status")).to_contain_text("To‘xtatildi.", timeout=60000)
        expect(page.locator("#csv")).to_be_enabled()
        page.locator("#file").set_input_files(sample)
        expect(page.locator("#status")).to_have_text("12 qator tayyor.")
        page.locator("#batch").click()
        expect(page.locator("#preview tr")).to_have_count(13)
        browser.close()
    print(
        "14 input probabilities matched. CSV/XLSX imports and exports, cancellation, restart and review messages passed."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("url")
    run(parser.parse_args().url)
