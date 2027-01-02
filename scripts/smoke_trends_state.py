"""Paired native Chromium provenance checks for the v003 weekly report.
Controlled worker/file timing is synthetic; unchanged valid exports also use
the existing pinned v003 weights. Neither is a new accuracy benchmark.
"""
import csv
import hashlib
import io
import subprocess
import threading
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from serve_web import Site, ThreadingHTTPServer

ROOT = Path(__file__).resolve().parents[1]
BASE = "cfa47016ef4092c87217538eadf29cca50856547"
BLOB = "6271fdf6a3d6a3a94d3162f98831ab8fcbe838b7"
A = "2026-12-22 Xizmat yaxshi.\n2026-12-22 Yetkazish sekin."
B = "2026-12-29 Narxi qimmat."
NOTICE = "Kirish o‘zgardi. Yangi hisobot tuzing."
MOCK = """
window.trendRequests = [];
window.trendHold = false;
window.trendRelease = null;
window.Worker = class {
    postMessage(data) {
        window.trendRequests.push(data.text);
        const finish = (error = false) => this.onmessage({data:{
            id:data.id, ...(error ? {error:"old worker error"} : {result:{
                label:data.text==="MODEL_SKIP"?"INVALID":data.text.includes("qimmat")?"NEG":"POS",
                confidence:0.8,status:"PREDICTED"
            }})
        }});
        if (window.trendHold) window.trendRelease = finish;
        else queueMicrotask(() => finish());
    }
};
Object.defineProperty(crypto, "getRandomValues", {value:a => {a[0]=20270101;return a}});
"""
FILE_TIMING = """
() => {
    const read = File.prototype.text;
    File.prototype.text = function() {
        if (this.name !== "late.csv") return read.call(this);
        const file=this;
        return new Promise((resolve,reject) => {
            window.trendFileRelease = () => read.call(file).then(resolve,reject);
        });
    };
}
"""


def old_source():
    data = subprocess.check_output(["git", "show", BASE + ":webapp/trends.js"], cwd=ROOT)
    assert hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest() == BLOB
    return data


def page_for(browser, url, baseline, mock, source):
    page = browser.new_page(viewport={"width":1280 if baseline else 390,"height":844})
    if mock:
        page.add_init_script(MOCK)
    def route(r):
        if not r.request.url.startswith(url + "/"):
            return r.abort()
        if baseline and r.request.url == url + "/trends.js":
            return r.fulfill(body=source, content_type="application/javascript")
        r.continue_()
    page.route("**/*", route)
    page.goto(url + "/trends.html")
    expect(page.locator("#analyse")).to_be_enabled()
    return page


def click_report(page):
    page.locator("#analyse").click()
    expect(page.locator("#notice")).to_have_text("Hisobot tayyor.", timeout=60000)
    expect(page.locator("#auditQueue")).to_be_visible()


def download(page, selector):
    with page.expect_download() as dl:
        page.locator(selector).click()
    return Path(dl.value.path()).read_bytes()


def rows(raw):
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))


def clear_expected(page):
    expect(page.locator("#report")).to_be_empty()
    for selector in ("#auditQueue", "#export", "#weekly", "#corrections", "#coverageExport"):
        expect(page.locator(selector)).to_have_count(0)
    expect(page.locator("#notice")).to_have_text(NOTICE)


def choose_file(page, name, text):
    page.locator("#input").set_input_files({"name":name, "mimeType":"text/csv", "buffer":text.encode()})


def valid_exports(page):
    page.locator("#comments").fill(A)
    click_report(page)
    first = [download(page, "#export"), download(page, "#weekly")]
    result = rows(first[0])
    assert [x["text"] for x in result] == ["Xizmat yaxshi", "Yetkazish sekin"]
    assert [x["date"] for x in result] == ["2026-12-22"] * 2
    page.locator('[data-decision="NEG"]').click()
    expect(page.locator("#reviewCount")).to_contain_text("Tekshirildi 1")
    first.append(download(page, "#corrections"))
    page.select_option("#reviewMode", "sample")
    expect(page.locator("#reviewCount")).to_contain_text("Model bahosi yashirilgan")
    expect(page.locator("#report > .grid3")).to_be_hidden()
    expect(page.locator("#corrections")).to_be_disabled()
    page.locator('[data-decision="NEU"]').click()
    expect(page.locator("#reviewCount")).to_contain_text("Tekshirildi 1")
    page.select_option("#reviewMode", "priority")
    expect(page.locator("#reviewCount")).to_contain_text("Tekshirildi 1")
    page.select_option("#reviewMode", "sample")
    expect(page.locator("#reviewCount")).to_contain_text("Tekshirildi 1")
    # One already labelled; visit both in same deterministic order. Replacement
    # is allowed, completion exposes results and the selected seed.
    for _ in range(2):
        page.locator('[data-decision="POS"]').click()
    expect(page.locator("#report > .grid3")).to_be_visible()
    expect(page.locator("#corrections")).to_be_enabled()
    first.append(download(page, "#corrections"))
    checked = rows(first[-1])
    assert len(checked)==2 and all(x["sample_seed"]=="20270101" and x["review_mode"]=="sample" for x in checked)
    return first


def exercise(browser, url, baseline, source):
    page = page_for(browser, url, baseline, True, source)
    errors=[]
    page.on("pageerror", lambda e: errors.append(str(e)))
    first = valid_exports(page)
    page.evaluate("""() => {
        window.oldTrendHandlers=["export","weekly","corrections","coverageExport"].map(k=>document.getElementById(k)?.onclick).filter(Boolean);
        window.oldTrendDecision=document.querySelector('[data-decision="NEG"]').onclick;
    }""")
    page.locator("#comments").fill(B)
    if baseline:
        expect(page.locator("#auditQueue")).to_be_visible()
        assert download(page, "#export")==first[0]
        assert download(page, "#weekly")==first[1]
        assert download(page, "#corrections")==first[3]
        print("BASELINE edited textarea retains all three stale exports", flush=True)
    else:
        clear_expected(page)
        # Even an artificially retained detached handler must no longer export
        # or try to update the now-removed review DOM.
        assert page.evaluate("""() => {
            let clicks=0;
            const old=HTMLAnchorElement.prototype.click;
            HTMLAnchorElement.prototype.click=()=>{clicks++};
            try {window.oldTrendHandlers.forEach(fn=>fn());window.oldTrendDecision();}
            finally {HTMLAnchorElement.prototype.click=old;}
            return clicks;
        }""")==0
    click_report(page)
    current = rows(download(page, "#export"))
    assert len(current)==1 and current[0]["text"]=="Narxi qimmat" and current[0]["date"]=="2026-12-29"
    expect(page.locator("#reviewCount")).to_contain_text("Tekshirildi 0")
    expect(page.locator("#corrections")).to_be_disabled()

    # A malformed CSV before the report-building phase used to keep the old
    # visible output and downloads. New selection clears the previous report.
    choose_file(page,"bad.csv","date,text\n2026-12-22,Xizmat yaxshi,extra\n")
    if not baseline:
        clear_expected(page)
    page.locator("#analyse").click()
    expect(page.locator("#notice")).to_contain_text("CSV ustunlari va qatorlarini")
    expect(page.locator("#analyse")).to_be_enabled()
    if baseline:
        assert rows(download(page,"#export"))==current
    else:
        expect(page.locator("#report")).to_be_empty()

    # Current valid CSV selection and recovery.
    choose_file(page,"fresh.csv","date,text\n2026-12-31,Yetkazish yaxshi\n")
    click_report(page)
    fresh=rows(download(page,"#export"))
    assert len(fresh)==1 and fresh[0]["text"]=="Yetkazish yaxshi"
    page.locator("#sample").click()
    if baseline:
        assert rows(download(page,"#export"))==fresh
    else:
        clear_expected(page)
    click_report(page)
    sample=download(page,"#export")
    page.locator('[data-decision="POS"]').click()
    # Reselecting the sample when it already is the actual input is a no-op.
    page.locator("#sample").click()
    page.locator("#input").dispatch_event("cancel")
    expect(page.locator("#reviewCount")).to_contain_text("Tekshirildi 1")
    assert download(page,"#export")==sample

    # Controlled worker boundary: edit while first sentence is pending.
    page.locator("#comments").fill(A)
    page.evaluate("window.trendHold=true;window.trendRelease=null")
    prior=page.evaluate("window.trendRequests.length")
    page.locator("#analyse").click()
    page.wait_for_function("typeof window.trendRelease==='function'")
    page.locator("#comments").fill(B)
    if not baseline:
        clear_expected(page)
    page.evaluate("window.trendHold=false;window.trendRelease()")
    expect(page.locator("#analyse")).to_be_enabled()
    if baseline:
        expect(page.locator("#auditQueue")).to_be_visible()
        assert rows(download(page,"#export"))==rows(first[0])
        assert page.evaluate("window.trendRequests.length")==prior+2
        print("BASELINE pending inference renders old text after input edit", flush=True)
    else:
        clear_expected(page)
        assert page.evaluate("window.trendRequests.length")==prior+1
    click_report(page)
    assert rows(download(page,"#export"))==current

    # A stale error must not overwrite the new-input notice.
    page.locator("#comments").fill(A)
    page.evaluate("window.trendHold=true;window.trendRelease=null")
    page.locator("#analyse").click()
    page.wait_for_function("typeof window.trendRelease==='function'")
    page.locator("#comments").fill(B)
    page.evaluate("window.trendHold=false;window.trendRelease(true)")
    expect(page.locator("#analyse")).to_be_enabled()
    if baseline:
        expect(page.locator("#notice")).to_have_text("old worker error")
    else:
        clear_expected(page)

    # Real CSV parser/file, only file read timing is controlled.
    page.evaluate(FILE_TIMING)
    choose_file(page,"late.csv","date,text\n2026-12-21,Xizmat yaxshi\n")
    prior=page.evaluate("window.trendRequests.length")
    page.locator("#analyse").click()
    page.wait_for_function("typeof window.trendFileRelease==='function'")
    choose_file(page,"new.csv","date,text\n2026-12-29,Narxi qimmat\n")
    page.evaluate("window.trendFileRelease()")
    expect(page.locator("#analyse")).to_be_enabled()
    if baseline:
        assert rows(download(page,"#export"))[0]["text"]=="Xizmat yaxshi"
        assert page.evaluate("window.trendRequests.length")==prior+1
        print("BASELINE delayed replaced CSV renders old file", flush=True)
    else:
        clear_expected(page)
        assert page.evaluate("window.trendRequests.length")==prior
    click_report(page)
    assert rows(download(page,"#export"))==current
    assert not errors, errors
    page.close()
    return first



def scope_fixture(browser, url, baseline, source):
    """Report coverage is separate from model predictions and legacy CSVs."""
    page = page_for(browser, url, baseline, True, source)
    reviews = [
        ("2026-12-22", "Xizmat yaxshi lekin xizmat qimmat."),
        ("2026-12-22", "Хизмат яхши лекин хизмат қиммат."),
        ("2026-12-22", "narx 4,5 ming so‘m"),
        ("2026-12-22", "Narx 3.5% oshdi"),
        ("2026-12-22", "Yaxshi. " * 150 + "Narxi qimmat."),
        ("2026-12-29", "ok. !"),
        ("2026-12-29", "MODEL_SKIP"),
        ("2026-12-22", "Yetkazish yaxshi emas"),
        ("2026-12-22", "a" * 1200),
        ("2026-12-29", "!!!!"),
    ]
    page.locator("#comments").fill("\n".join(date+" "+text for date,text in reviews))
    click_report(page)
    requests = page.evaluate("window.trendRequests")
    expected = ["Xizmat yaxshi", "xizmat qimmat", "Хизмат яхши лекин хизмат қиммат",
                "narx 4", "5 ming so‘m", "Narx 3", "5% oshdi"] + ["Yaxshi"]*150 + [
                "MODEL_SKIP", "Yetkazish yaxshi emas", "a"*1200]
    assert requests == expected, "segmentation changed unexpectedly"
    old_fields = [download(page,"#export"), download(page,"#weekly")]
    assert len(rows(old_fields[0])) == 159
    assert len(rows(old_fields[1])) == 1 and rows(old_fields[1])[0]["week"]=="2026-12-21"
    page.locator('[data-decision="POS"]').click()
    old_fields.append(download(page,"#corrections"))
    if baseline:
        expect(page.locator("#coverageExport")).to_have_count(0)
    else:
        scope = page.locator("#inputScope")
        expect(scope).to_contain_text("Jami 10 sharhdan 7 tasida baholangan qismlar bor; 3 tasi bahosiz.")
        expect(scope).to_contain_text("1 ta sharh 1 200 UTF-16 kod birligida kesildi.")
        expect(scope).to_contain_text("Baholangan qismlar: 159.")
        expect(scope.locator("tbody tr").nth(0).locator("td")).to_have_text(
            ["2026-12-21","7","7","0","1","159","0","0"])
        expect(scope.locator("tbody tr").nth(1).locator("td")).to_have_text(
            ["2026-12-28","3","0","3","0","0","1","1"])
        data=rows(download(page,"#coverageExport"))
        scored=[2,1,2,2,150,0,0,1,1,0]
        assert len(data)==10
        offset=0
        for idx,(row,(date,text),count) in enumerate(zip(data,reviews,scored),1):
            units=len(text.encode("utf-16-le"))//2
            assert row=={
                "source_row":str(idx), "date":date, "week":"2026-12-28" if date=="2026-12-29" else "2026-12-21",
                "source_utf16_units":str(units),"prefix_utf16_units":str(min(units,1200)), "clipped_utf16_units":str(max(0,units-1200)),
                "scored_fragments":str(count), "skipped_short_fragments":str(int(idx==6)),
                "unscored_model_fragments":str(int(idx==7)), "first_scored_fragment":str(offset+1) if count else "",
                "last_scored_fragment":str(offset+count) if count else "", "method":"weekly-fragments-v1",
            }, row
            offset+=count
        page.select_option("#reviewMode","sample")
        expect(scope).to_be_hidden()
        page.select_option("#reviewMode","priority")
        expect(scope).to_be_visible()
        page.evaluate("window.oldCoverage=document.querySelector('#coverageExport').onclick")
        # Actual CSV parser: blank physical line and quoted embedded newline;
        # source_row uses parsed records, not physical line number.
        choose_file(page,"scope.csv",'date,text\n2026-12-22,"Yaxshi.\nQimmat."\n\n2026-12-29,ok\n')
        clear_expected(page)
        assert page.evaluate("""() => {
            let clicks=0;const old=HTMLAnchorElement.prototype.click;
            HTMLAnchorElement.prototype.click=()=>clicks++;
            try{window.oldCoverage()}finally{HTMLAnchorElement.prototype.click=old}
            return clicks
        }""")==0
        click_report(page)
        data=rows(download(page,"#coverageExport"))
        assert [r["source_row"] for r in data]==["1","2"]
        assert [r["scored_fragments"] for r in data]==["2","0"]
        # Zero scored rows: no fake metrics or review/weekly exports, but
        # the input coverage is still available.
        page.locator("#comments").fill("2026-12-29 ok. !\n2026-12-29 MODEL_SKIP")
        page.locator("#analyse").click()
        expect(page.locator("#notice")).to_have_text("Tahlil uchun yetarli matn topilmadi")
        expect(page.locator("#inputScope")).to_contain_text("2 tasi bahosiz")
        for selector in ("#auditQueue","#export","#weekly","#corrections"):
            expect(page.locator(selector)).to_have_count(0)
        assert [r["scored_fragments"] for r in rows(download(page,"#coverageExport"))]==["0","0"]
        # Length units are UTF-16, including supplementary characters.
        page.locator("#comments").fill("2026-12-29 "+"😀"*601)
        click_report(page)
        row=rows(download(page,"#coverageExport"))[0]
        assert [row[k] for k in ("source_utf16_units","prefix_utf16_units","clipped_utf16_units")]==["1202","1200","2"]
    page.close()
    return old_fields

def actual_model(browser,url,baseline,source):
    page=page_for(browser,url,baseline,False,source)
    page.locator("#comments").fill(A+"\n"+B)
    click_report(page)
    result=[download(page,"#export"),download(page,"#weekly")]
    data=rows(result[0])
    assert len(data)==3 and all(x["label"] in ("NEG","NEU","POS") and 0<=float(x["confidence"])<=1 for x in data)
    page.close()
    return result


def main():
    source=old_source()
    with ThreadingHTTPServer(("127.0.0.1",0),Site) as server:
        threading.Thread(target=server.serve_forever,daemon=True).start()
        url=f"http://127.0.0.1:{server.server_port}"
        try:
            with sync_playwright() as p:
                browser=p.chromium.launch(headless=True,args=["--no-sandbox"])
                try:
                    old=exercise(browser,url,True,source)
                    new=exercise(browser,url,False,source)
                    assert old==new
                    assert scope_fixture(browser,url,True,source)==scope_fixture(browser,url,False,source)
                    assert actual_model(browser,url,True,source)==actual_model(browser,url,False,source)
                finally:
                    browser.close()
        finally:
            server.shutdown()
    print("PASS native weekly-report provenance, exact same-input CSVs and actual v003 predictions preserved. Controlled timing only; no new accuracy claim.",flush=True)


if __name__=="__main__":
    main()
