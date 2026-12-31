"""Paired native Chromium regression: actual declared v002/v003 assets, not accuracy."""
import csv
import hashlib
import io
import shutil
import tempfile
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from openpyxl import Workbook, load_workbook
from playwright.sync_api import expect, sync_playwright
from serve_web import ASSETS, materialize, verify
from ml.src.review import MESSAGES

ROOT = Path(__file__).resolve().parents[1]
TARGETS = [
    [
        "Мен мамнун эмасман. +998 00 000 00 00",
        "negation"
    ],
    [
        "Хизматни ёқтирмадим. +998 00 000 00 00",
        "negation"
    ],
    [
        "Хизмат яхши эмас. +998 00 000 00 00",
        "negation"
    ],
    [
        "Хизмат ёмон, лекин тўлов осон. +998 00 000 00 00",
        "contrast"
    ],
    [
        "+998 00 000 00 00эмасман.",
        "negation"
    ],
    [
        "Мен +998 00 000 00 00 мамнун эмасман. +998 00 000 00 00",
        "negation"
    ],
    [
        "Хизмат яхши эмас. +998\t00\n000 00 00",
        "negation"
    ]
]
CONTROLS = [
    "Мен мамнун эмасман.",
    "Мен мамнун эмасман. 123",
    "Men mamnun emasman. +998 00 000 00 00",
    "Хизмат йўқ. +998 00 000 00 00",
    "Хизмат жуда яхши. +998 00 000 00 00",
    "Хизмат эмасман. PDF +998 00 000 00 00",
    "Хизмат эмасман. test@example.invalid +998 00 000 00 00",
    "Хизмат эмасман. [telefon] +998 00 000 00 00",
    "Хизмат эмасман. +998 00",
    "Хизмат яхши. +998 00 000 00 00 12",
    "Хизмат аммони яхши. +998 00 000 00 00",
    "Хорошо, но дорого. +998 00 000 00 00",
    "Хизмат яхши эмас. +998 00 000 00 000",
    "=1+1"
]
BASELINE_FRAGMENT = r'''  if (
    /(^|[^\p{L}])(?:lekin|ammo|biroq|but|но|однако)(?=$|[^\p{L}])/iu.test(
      original,
    ) ||
    /(^|[^\p{L}])(?:lekin|ammo|biroq)(?=$|[^\p{L}])/iu.test(text)
  )
    reasons.push("contrast");
  if (
    /(?<![\p{L}\p{N}_])(?:yo[\x27‘’ʻʼ`´]q|йўқ)(?![\p{L}\p{N}_])/iu.test(original) ||
    (text.match(/[\p{L}]+/gu) || []).some((word) =>
      /^(?:emas(?:man|san|miz|siz)?|[\p{L}]*(?:madim|madi|maydi|magan))$/iu.test(word),
    )
  )
    reasons.push("negation");
'''
EXPECTED_BASELINE_BLOB = "28e8af6caf67228bd56417ce80248a854c8e4b31"


def git_blob(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def baseline_worker(source):
    start = source.index("  // The model keeps the original [telefon] mask.")
    end = source.index("  return {\n    label", start)
    result = (source[:start] + BASELINE_FRAGMENT + source[end:]).encode()
    assert git_blob(result) == EXPECTED_BASELINE_BLOB, "baseline must be the exact previous worker"
    return result


def input_file(texts, fmt):
    if fmt == "csv":
        buffer = io.StringIO(newline="")
        writer = csv.writer(buffer, quoting=csv.QUOTE_ALL)
        writer.writerow(["matn"])
        writer.writerows([t] for t in texts)
        return {"name": "authored.csv", "mimeType": "text/csv", "buffer": buffer.getvalue().encode()}
    book = Workbook()
    sheet = book.active
    sheet.append(["matn"])
    for t in texts:
        sheet.append([t])
        sheet.cell(sheet.max_row, 1).data_type = "s"
    buffer = io.BytesIO()
    book.save(buffer)
    return {"name": "authored.xlsx", "mimeType": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "buffer": buffer.getvalue()}


def csv_safe(t):
    # Tests include formula prefix, leading + and multiline interior whitespace.
    import re
    return "'" + t if re.match(r"\s*[=+@-]|[\t\r\n]", t) else t


def download(page, fmt):
    with page.expect_download(timeout=60000) as dl:
        page.locator("#" + fmt).click()
    if fmt == "csv":
        with open(dl.value.path(), encoding="utf-8-sig", newline="") as f:
            return list(csv.reader(f))
    with open(dl.value.path(), "rb") as f:
        entries = list(load_workbook(f, read_only=True, data_only=False).active.rows)
        assert not any(c.data_type == "f" for row in entries for c in row)
        return [[c.value for c in row] for row in entries]


def batch(page, texts, preds, version, import_format):
    page.locator("#file").set_input_files(input_file(texts, import_format))
    expect(page.locator("#status")).to_have_text(f"{len(texts)} qator tayyor.", timeout=60000)
    page.locator("#batch").click()
    expect(page.locator("#preview tr")).to_have_count(min(15, len(texts)) + 1)
    review_count = sum(r["status"] == "NEEDS_REVIEW" for r in preds)
    expect(page.locator("#status")).to_contain_text(f"Tekshirish kerak {review_count}")
    label_names = {"NEG": "Salbiy", "NEU": "Neytral", "POS": "Ijobiy"}
    status_names = {"PREDICTED": "Bashorat", "NEEDS_REVIEW": "Tekshirish kerak"}
    for i, (text, pred) in enumerate(zip(texts[:15], preds[:15]), 1):
        expect(page.locator("#preview tr").nth(i).locator("td")).to_have_text([
            str(i), text, label_names[pred["label"]], f"{pred['confidence'] * 100:.1f}%",
            status_names[pred["status"]],
        ], use_inner_text=False)
    results = {}
    for fmt in ("csv", "xlsx"):
        rows = download(page, fmt)
        assert rows[0] == ["qator", "matn", "sentiment", "ishonch", "holat", "model"]
        assert len(rows) == len(texts) + 1
        for i, (row, text, pred) in enumerate(zip(rows[1:], texts, preds), 1):
            assert int(row[0]) == i
            assert row[1] == csv_safe(text), (import_format, fmt, row, text)
            assert row[2] == pred["label"] and row[4] == pred["status"] and row[5] == version
            assert abs(float(row[3]) - pred["confidence"]) < 1e-12
        results[fmt] = rows
    return results


def arm(browser, base_url, arm_name, subdir, version):
    # Asset bytes are verified before serving; network is local-only.
    page = browser.new_page()
    page.route("**/*", lambda route: route.continue_() if route.request.url.startswith(base_url + "/") else route.abort())
    with page.expect_event("worker", timeout=60000) as event:
        page.goto(f"{base_url}/{arm_name}/{subdir}index.html")
    assert event.value.url == f"{base_url}/{arm_name}/{subdir}worker.js"
    expect(page.locator("#version")).to_have_text(version)
    texts = [t for t, code in TARGETS] + CONTROLS
    predictions = [page.evaluate('(text)=>request("single",{text})', t) for t in texts]
    for pred in predictions:
        assert len(pred["probs"]) == 3 and abs(sum(pred["probs"]) - 1) < 1e-12
    # Visible single result and cue match the actual worker response.
    page.locator("#text").fill(texts[0])
    page.locator("#go").click()
    expect(page.locator("#result .badge")).to_be_visible()
    for warning in predictions[0]["review_messages"]:
        expect(page.locator("#result")).to_contain_text(warning)
    exports = {}
    for fmt in ("csv", "xlsx"):
        exports[fmt] = batch(page, texts, predictions, version, fmt)
    # Actual cancellation and restart with same worker/model.
    large = input_file([texts[0]] * 5000, "csv")
    page.locator("#file").set_input_files(large)
    expect(page.locator("#status")).to_have_text("5000 qator tayyor.")
    page.locator("#batch").click()
    page.locator("#cancel").click()
    expect(page.locator("#status")).to_contain_text("To‘xtatildi.", timeout=60000)
    rows = download(page, "csv")
    assert len(rows) <= 5000
    expect(page.locator("#status")).to_contain_text(f"{len(rows)-1} / 5000 qator tayyor")
    review_count = sum(row[4] == "NEEDS_REVIEW" for row in rows[1:])
    expect(page.locator("#status")).to_contain_text(f"Tekshirish kerak {review_count}")
    batch(page, texts[:1], predictions[:1], version, "csv")
    page.close()
    return predictions, exports


def run():
    source = (ROOT / "webapp/worker.js").read_bytes()
    assert source == (ROOT / "webapp/service/worker.js").read_bytes() == (ROOT / "infrastructure/space/worker.js").read_bytes()
    old = baseline_worker(source.decode())
    # Use only this project's existing manifest and normal checksum-verified
    # materialization. No external input data or alternate download routes.
    for key, item in ASSETS.items():
        materialize(key, check=True)
        verify(ROOT / "webapp" / key, item)
        print("Verified declared asset", key, item["sha256"], flush=True)
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for name, worker in (("before", old), ("after", source)):
            shutil.copytree(ROOT / "webapp", folder / name)
            for subdir in ("", "service"):
                (folder / name / subdir / "worker.js").write_bytes(worker)
        handler = partial(SimpleHTTPRequestHandler, directory=tmp)
        with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                with sync_playwright() as p:
                    browser = p.chromium.launch()
                    url = f"http://127.0.0.1:{server.server_port}"
                    for version, branch in (("usi-cpu-v002", ""), ("usi-cpu-v003", "service/")):
                        before, before_exports = arm(browser, url, "before", branch, version)
                        after, after_exports = arm(browser, url, "after", branch, version)
                        for i, (a, b) in enumerate(zip(before, after)):
                            for field in ("label", "confidence", "probs"):
                                assert a[field] == b[field], (version, i, field)
                            if i < len(TARGETS):
                                text, code = TARGETS[i]
                                msg = MESSAGES[code]
                                assert msg not in a["review_messages"] and msg in b["review_messages"], (version, text, a, b)
                                assert set(b["review_messages"]) == set(a["review_messages"]) | {msg}
                                assert b["status"] == "NEEDS_REVIEW"
                                print(version, i, a["status"], "->", b["status"], a["confidence"], code, flush=True)
                            else:
                                assert a == b, (version, CONTROLS[i-len(TARGETS)], a, b)
                        for source_fmt in ("csv", "xlsx"):
                            for dest_fmt in ("csv", "xlsx"):
                                for i, (a, b) in enumerate(zip(before_exports[source_fmt][dest_fmt], after_exports[source_fmt][dest_fmt])):
                                    assert a[:4] == b[:4] and a[5:] == b[5:], (version, i, a, b)
                                    if i == 0 or i > len(TARGETS):
                                        assert a == b
                                    else:
                                        assert a[4] == before[i-1]["status"] and b[4] == after[i-1]["status"]
                        print(version, f"{len(TARGETS)} cue targets + {len(CONTROLS)} unchanged controls; actual raw probability parity, CSV/XLSX both imports/exports, cancellation/restart passed.", flush=True)
                    browser.close()
            finally:
                server.shutdown()


if __name__ == "__main__":
    run()
