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
        # Exact browser release: review status belongs beside confidence, and
        # full processed count must include rows outside the 15-row preview.
        review_texts = ['Xizmat a’lo, rahmat! "Juda yaxshi".',
                        "Buyurtma kech keldi, juda yomon.",
                        "Buyurtma 12-may kuni topshirildi.",
                        "=1+1", "", "Xizmat yaxshi lekin narxi qimmat.",
                        "Хизмат яхши лекин нархи қиммат."] + ["=1+1"] * 13
        expected = []
        for text in review_texts:
            if not text:
                expected.append({"label": "INVALID", "confidence": "", "status": "INVALID"})
            else:
                expected.append(page.evaluate('(text)=>request("single",{text})', text))
        assert expected[5] == expected[6] and expected[6]["status"] == "NEEDS_REVIEW"
        assert expected[3]["status"] == "NEEDS_REVIEW"
        assert expected[3]["confidence"] > .9
        assert any(r["status"] == "PREDICTED" for r in expected)
        review_count = sum(r["status"] == "NEEDS_REVIEW" for r in expected)
        assert review_count > 15
        stream = io.StringIO(newline="")
        writer = csv.writer(stream, quoting=csv.QUOTE_ALL)
        writer.writerow(["matn", "domen"])
        writer.writerows((t, "sun’iy") for t in review_texts)
        page.locator("#file").set_input_files({
            "name": "review-status.csv", "mimeType": "text/csv",
            "buffer": stream.getvalue().encode(),
        })
        expect(page.locator("#status")).to_have_text("20 qator tayyor.")
        page.locator("#batch").click()
        expect(page.locator("#preview tr")).to_have_count(16)
        expect(page.locator("#status")).to_contain_text(f"Tekshirish kerak {review_count}")
        expect(page.locator("#preview th")).to_have_text(["Qator", "Matn", "Sentiment", "Ishonch", "Holat"])
        status_names = {"PREDICTED":"Bashorat", "NEEDS_REVIEW":"Tekshirish kerak", "INVALID":"Yaroqsiz"}
        label_names = {"NEG":"Salbiy", "NEU":"Neytral", "POS":"Ijobiy", "INVALID":"Yaroqsiz"}
        for i, prediction in enumerate(expected[:15], start=1):
            confidence = prediction["confidence"]
            cells = [str(i), review_texts[i-1], label_names[prediction["label"]],
                     "—" if confidence == "" else f"{confidence*100:.1f}%",
                     status_names[prediction["status"]]]
            expect(page.locator("#preview tr").nth(i).locator("td")).to_have_text(cells)
        # Check exports against the existing six columns and original worker
        # predictions, including quoted content and an inert formula-like string.
        for fmt in ("csv", "xlsx"):
            with page.expect_download(timeout=60000) as dl:
                page.locator("#" + fmt).click()
            if fmt == "csv":
                with open(dl.value.path(), encoding="utf-8-sig", newline="") as f:
                    rows = list(csv.reader(f))
            else:
                with open(dl.value.path(), "rb") as f:
                    sheet = load_workbook(f, read_only=True, data_only=False).active
                    entries = list(sheet.rows)
                    assert not any(c.data_type == "f" for row in entries for c in row)
                    rows = [[c.value for c in row] for row in entries]
            assert rows[0] == ["qator","matn","sentiment","ishonch","holat","model"]
            assert len(rows) == len(review_texts) + 1
            for i, (text, prediction) in enumerate(zip(review_texts,expected), start=1):
                row = rows[i]
                assert int(row[0]) == i
                assert (row[1] or "") == ("'=1+1" if text == "=1+1" else text)
                assert row[2] == prediction["label"] and row[4] == prediction["status"]
                assert row[5] == "usi-cpu-v002"
                if prediction["confidence"] == "":
                    assert row[3] in ("", None)
                else:
                    assert abs(float(row[3]) - prediction["confidence"]) < 1e-12
        page.locator("#column").select_option("domen")
        expect(page.locator("#preview tr")).to_have_count(0)
        expect(page.locator("#csv")).to_be_disabled()
        expect(page.locator("#xlsx")).to_be_disabled()
        expect(page.locator("#status")).not_to_contain_text("Tekshirish kerak")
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
        contrast_pairs = [
            ("Xizmat yaxshi lekin narxi qimmat.", "Хизмат яхши лекин нархи қиммат."),
            ("Taom yaxshi, ammo narxi qimmat.", "Таом яхши, аммо нархи қиммат."),
            ("Xizmat yaxshi, biroq sekin.", "Хизмат яхши, бироқ секин."),
        ]
        for latin, cyrillic in contrast_pairs:
            a = page.evaluate('(text)=>request("single",{text})', latin)
            b = page.evaluate('(text)=>request("single",{text})', cyrillic)
            assert a == b, (latin, cyrillic, a, b)
            assert b["status"] == "NEEDS_REVIEW"
            assert MESSAGES["contrast"] in b["review_messages"]
        for text, contrast in [
            ("Хизмат яхши, нархи қиммат.", False),
            ("Аммофос", False),
            ("Хорошо, но дорого.", True),
            ("Хорошо, однако дорого.", True),
            ("Xizmat яхши lekin qimmat.", True),
        ]:
            client = page.evaluate('(text)=>request("single",{text})', text)
            assert (MESSAGES["contrast"] in client["review_messages"]) == contrast, text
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
        with page.expect_download(timeout=60000) as dl:
            page.locator("#csv").click()
        with open(dl.value.path(), encoding="utf-8-sig") as f:
            cancelled_rows = list(csv.DictReader(f))
        cancelled_reviews = sum(row["holat"] == "NEEDS_REVIEW" for row in cancelled_rows)
        expect(page.locator("#status")).to_contain_text(f"{len(cancelled_rows)} / 5000 qator tayyor")
        expect(page.locator("#status")).to_contain_text(f"Tekshirish kerak {cancelled_reviews}")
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
