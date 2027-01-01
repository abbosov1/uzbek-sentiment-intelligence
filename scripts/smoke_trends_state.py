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
                label:data.text.includes("qimmat")?"NEG":"POS",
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
    for selector in ("#auditQueue", "#export", "#weekly", "#corrections"):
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
        window.oldTrendHandlers=["export","weekly","corrections"].map(k=>document.getElementById(k).onclick);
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
                    assert actual_model(browser,url,True,source)==actual_model(browser,url,False,source)
                finally:
                    browser.close()
        finally:
            server.shutdown()
    print("PASS native weekly-report provenance, exact same-input CSVs and actual v003 predictions preserved. Controlled timing only; no new accuracy claim.",flush=True)


if __name__=="__main__":
    main()
