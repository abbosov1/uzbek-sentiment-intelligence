"""Exercise the full browser workflow and optionally record the product walkthrough."""

import argparse
import os
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def run(url, out):
    with sync_playwright() as p:
        engine = os.environ.get("USI_BROWSER", "chromium")
        browser = p[engine].launch(
            executable_path=os.getenv("CHROME_BIN") if engine == "chromium" else None
        )
        options = {
            "viewport": {"width": 1440, "height": 900},
            "reduced_motion": "reduce",
        }
        if out:
            out.mkdir(parents=True, exist_ok=True)
            options.update(
                record_video_dir=ROOT / ".cache/recording",
                record_video_size={"width": 1440, "height": 900},
            )
        context = browser.new_context(**options)
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))

        def snap(name):
            if out:
                page.screenshot(path=out / (name + ".png"), animations="disabled")
                page.wait_for_timeout(1200)

        def navigate(key, title):
            page.locator(f'nav a[href="#{key}"]').click()
            expect(page.get_by_role("heading", name=title, exact=True)).to_be_visible()

        try:
            page.goto(url)
            expect(page.locator("#quick")).to_be_visible()
            page.locator("#quick").fill("Yetkazib berish juda sekin bo‘ldi.")
            page.get_by_role("button", name="Tahlil qilish", exact=True).click()
            expect(page.locator(".quick-result .badge")).to_have_text("Salbiy")
            page.get_by_role("button", name="Kirish", exact=True).click()
            expect(page.get_by_role("dialog")).to_be_visible()
            page.keyboard.press("Escape")
            expect(page.get_by_role("dialog")).not_to_be_visible()
            snap("landing")
            page.get_by_role("button", name="Demoni ochish").click()
            expect(page.locator(".metric.feature strong")).to_be_visible()
            snap("dashboard")
            navigate("analyzer", "Matn tahlili")
            page.get_by_label("Sharh matni").fill(
                "Xizmatdan juda mamnunman, katta rahmat!"
            )
            page.get_by_role("button", name="Tahlil qilish", exact=True).click()
            expect(page.locator(".result-major .badge")).to_have_text("Ijobiy")
            page.get_by_label("Tarixdan qidirish").fill("Xizmatdan juda mamnunman")
            expect(page.locator("main table tbody tr")).to_have_count(1)
            page.get_by_label("Tarixdan qidirish").fill("")
            snap("analyzer")
            navigate("batch", "Fayl tahlili")
            page.get_by_label("Fayl tanlash").set_input_files(
                ROOT / "frontend/public/namuna.csv"
            )
            page.get_by_role("button", name="Yuklash", exact=True).click()
            page.get_by_role("button", name="Tahlilni boshlash").click()
            expect(page.get_by_text("12 ta tahlil qilindi", exact=False)).to_be_visible(
                timeout=60000
            )
            with page.expect_download() as dl:
                page.get_by_role("button", name="XLSX", exact=True).click()
            assert dl.value.suggested_filename.endswith(".xlsx")
            snap("batch")
            navigate("datasets", "Datasetlar")
            page.get_by_role("button", name="namuna.csv").click()
            expect(page.get_by_label("Dataset versiyasi")).to_be_visible()
            navigate("analytics", "Analitika")
            expect(page.locator(".metric.feature strong")).to_be_visible()
            snap("analytics")
            navigate("reports", "Hisobotlar")
            page.get_by_label("Format").select_option("pdf")
            page.get_by_role("button", name="Hisobot yaratish").click()
            row = page.locator("tr").filter(
                has=page.get_by_role("cell", name="PDF", exact=True)
            )
            with page.expect_download() as dl:
                row.get_by_role("link", name="Yuklash").click()
            assert dl.value.suggested_filename.endswith(".pdf")
            navigate("models", "Model Lab")
            expect(page.get_by_text("usi-cpu-v", exact=False).first).to_be_visible()
            snap("model-lab")
            navigate("settings", "Sozlamalar")
            page.locator(".topbar").get_by_role("button", name="Rang rejimi").click()
            expect(page.locator("html")).to_have_attribute("data-theme", "dark")
            page.set_viewport_size({"width": 375, "height": 812})
            page.get_by_role("button", name="Menyu", exact=True).click()
            page.locator('nav a[href="#analyzer"]').click()
            expect(
                page.get_by_role("heading", name="Matn tahlili", exact=True)
            ).to_be_visible()
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), (
                "Mobile page overflows viewport"
            )
            snap("mobile")
            me = page.request.get(url.rstrip("/") + "/api/v1/me").json()
            page.request.post(
                url.rstrip("/") + "/api/v1/auth/logout",
                headers={"x-csrf-token": me["csrf"]},
            )
            page.get_by_label("Sharh matni").fill("Yaxshi xizmat")
            page.get_by_role("button", name="Tahlil qilish", exact=True).click()
            expect(
                page.get_by_role("button", name="Kirish", exact=True)
            ).to_be_visible()
            expect(page.get_by_text("Sessiya tugadi.", exact=False)).to_be_visible()
            assert not errors, errors
            print("Browser workflow passed for desktop and mobile.")
        finally:
            video = page.video
            context.close()
            if out and video:
                video.save_as(ROOT / ".cache/walkthrough.webm")
            browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("url")
    parser.add_argument("--capture", type=Path)
    args = parser.parse_args()
    run(args.url, args.capture)
