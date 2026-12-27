"""Compare public browser predictions with the Python release and round-trip both file formats."""

import argparse
import csv
import io
import os
import threading
from serve_web import Site, ThreadingHTTPServer
from pathlib import Path
from openpyxl import Workbook, load_workbook
from playwright.sync_api import expect, sync_playwright
from ml.src.inference import predictor

ROOT = Path(__file__).resolve().parents[1]


def check_review_ui(browser):
    # Test the real trends page with deterministic mocked predictions, not model accuracy.
    with ThreadingHTTPServer(("127.0.0.1", 0), Site) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            page = browser.new_page(viewport={"width":390,"height":844})
            page.add_init_script("""window.Worker = class {
                postMessage(data) {
                    const text = data.text || "";
                    queueMicrotask(() => this.onmessage({data:{id:data.id,result:{
                        label:text.includes("qimmat")?"NEG":"POS", confidence:0.8,
                        status:"PREDICTED"}}}));
                }
            };""")
            page.goto(f"http://127.0.0.1:{server.server_port}/trends.html", timeout=30000)
            page.locator("#analyse").click()
            expect(page.locator("#auditQueue")).to_be_visible()
            page.select_option("#reviewMode","sample")
            expect(page.locator("#reviewCount")).to_contain_text("Model bahosi yashirilgan")
            expect(page.locator("#report > .grid3")).to_be_hidden()
            expect(page.locator("#corrections")).to_be_disabled()
            count = int(page.locator("#reviewCount").inner_text().split(" / ")[1].split(" · ")[0])
            page.locator('[data-decision="POS"]').click()
            expect(page.locator("#reviewCount")).to_contain_text("Tekshirildi 1")
            page.select_option("#reviewMode","priority")
            expect(page.locator("#reviewCount")).to_contain_text("Tekshirildi 0")
            page.select_option("#reviewMode","sample")
            expect(page.locator("#reviewCount")).to_contain_text("Tekshirildi 1")
            # Switching modes restarts the cursor; label each selected index.
            for i in range(count):
                page.locator('[data-decision="NEU"]').click()
            expect(page.locator("#reviewCount")).to_contain_text(f"Tekshirildi {count}")
            expect(page.locator("#report > .grid3")).to_be_visible()
            expect(page.locator("#corrections")).to_be_enabled()
            with page.expect_download() as dl:
                page.locator("#corrections").click()
            with open(dl.value.path(), encoding="utf-8-sig") as f:
                rows = list(csv.DictReader(f))
                assert len(rows) == count
                assert all(r["review_mode"] == "sample" and r["sample_seed"] for r in rows)
            page.close()
        finally:
            server.shutdown()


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
        # Editing/clearing a review must not leave a prior prediction attached.
        page.locator("#text").fill("Yetkazish kechikdi.")
        expect(page.locator("#result .badge")).to_have_count(0)
        page.locator("#text").fill("")
        page.locator("#go").click()
        expect(page.locator("#singleError")).to_contain_text("1–5 000")
        expect(page.locator("#result .badge")).to_have_count(0)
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
        # Actual release model and UI: changing columns requires a new batch,
        # never exporting the earlier column as if it belonged to the selection.
        two_columns = {
            "name": "ikki-ustun.csv",
            "mimeType": "text/csv",
            "buffer": "matn,izoh\nBirinchi sharh yaxshi,Ikkinchi sharh yomon\n".encode(),
        }
        page.locator("#file").set_input_files(two_columns)
        expect(page.locator("#status")).to_have_text("1 qator tayyor.")
        page.locator("#batch").click()
        expect(page.locator("#preview tr")).to_have_count(2)
        expect(page.locator("#preview")).to_contain_text("Birinchi sharh yaxshi")
        page.locator("#column").select_option("izoh")
        expect(page.locator("#preview tr")).to_have_count(0)
        expect(page.locator("#csv")).to_be_disabled()
        expect(page.locator("#xlsx")).to_be_disabled()
        page.locator("#batch").click()
        expect(page.locator("#preview")).to_contain_text("Ikkinchi sharh yomon")
        with page.expect_download(timeout=60000) as dl:
            page.locator("#csv").click()
        with open(dl.value.path(), encoding="utf-8-sig") as f:
            rows = list(csv.reader(f))
            assert len(rows) == 2 and rows[1][1] == "Ikkinchi sharh yomon"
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
        # Actual packaged worker, using the release model, not mocked review output.
        from ml.src.review import MESSAGES
        negation_cases = ["Xizmat sifati yo‘q.", "Mahsulot yo\'q.", "Хизмат йўқ.", "Siz avvalgidek yaxshi emassiz.", "Gap yo‘q, juda yaxshi!"]
        for text in negation_cases:
            client = page.evaluate('(text)=>request("single",{text})', text)
            assert client["status"] == "NEEDS_REVIEW", text
            assert MESSAGES["negation"] in client["review_messages"], text
            if text != "Хизмат йўқ.":
                server = predictor().predict([text])[0]
                assert server["label"] == client["label"], text
                assert abs(server["confidence"] - client["confidence"]) < 1e-5, text
        assert (ROOT / "infrastructure/space/worker.js").read_bytes() == (ROOT / "webapp/worker.js").read_bytes() == (ROOT / "webapp/service/worker.js").read_bytes()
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
        check_review_ui(browser)
        browser.close()
    print(
        "14 input probabilities matched. CSV/XLSX imports and exports, result provenance, cancellation, restart and review messages passed."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("url")
    run(parser.parse_args().url)
