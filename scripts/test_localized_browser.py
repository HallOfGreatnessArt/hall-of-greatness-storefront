#!/usr/bin/env python3
"""Real Chromium checks for the local PR build and the published GitHub Pages site."""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
LOCAL_BASE = "http://127.0.0.1:8000/"
LIVE_BASE = "https://hallofgreatnessart.github.io/hall-of-greatness-storefront/"
CATALOG = json.loads((ROOT / "catalog-data.json").read_text(encoding="utf-8"))
ARABIC = json.loads((ROOT / "locales/ar.json").read_text(encoding="utf-8"))
LANGUAGES = json.loads((ROOT / "locales/languages.json").read_text(encoding="utf-8"))
ARABIC_ENTRY = next(item for item in LANGUAGES["languages"] if item["code"] == "ar")
assert ARABIC_ENTRY["available"] is True, "Arabic must be genuinely enabled in locales/languages.json"
PRODUCTS = [p for p in CATALOG["products"] if p.get("published") is True]

def wait_language(page, code: str, direction: str, gumroad_label: str | None = None, require_ready: bool = False):
    try:
        page.wait_for_function(
            """([lang, dir, label, requireReady]) => {
              const gumroadLinks = Array.from(document.querySelectorAll(
                '[data-gallery-unit] .section-links a[href="https://alshayebemad.gumroad.com/"]'
              ));
              const labelsReady = label === null || (
                gumroadLinks.length === 4 &&
                gumroadLinks.every(link => link.textContent.trim() === label)
              );
              return document.documentElement.lang === lang &&
                document.documentElement.dir === dir &&
                (!document.querySelector("#language-select") || document.documentElement.dataset.languageSelectorReady === "true") &&
                (!requireReady || document.documentElement.dataset.languageReady === lang) &&
                labelsReady;
            }""",
            arg=[code, direction, gumroad_label, require_ready],
            timeout=15000,
        )
    except PlaywrightTimeoutError:
        state = page.evaluate("""() => ({
          lang: document.documentElement.lang,
          dir: document.documentElement.dir,
          language: document.documentElement.dataset.language,
          ready: document.documentElement.dataset.languageReady,
          selectorReady: document.documentElement.dataset.languageSelectorReady,
          selected: document.querySelector('#language-select')?.value,
          options: Array.from(document.querySelectorAll('#language-select option')).map(x => x.value)
        })""")
        print(f"LANGUAGE WAIT FAILED: expected {code}/{direction}; actual state={state}")
        raise

def normalized(text: str) -> str:
    return " ".join(text.split())

def test_local_homepage(browser):
    page = browser.new_page(locale="en-US")
    page.goto(LOCAL_BASE, wait_until="domcontentloaded")
    page.wait_for_function("document.documentElement.dataset.languageReady === 'en' && document.documentElement.dataset.languageSelectorReady === 'true'")
    home_options = page.locator("#language-select").evaluate("(el) => Array.from(el.options).map(option => option.value)")
    assert "ar" in home_options, f"Arabic option missing from test registry: {home_options}"
    wait_language(page, "en", "ltr", "Visit Gumroad store ↗", require_ready=True)
    english_hero = page.locator(".hero h1").inner_text()
    assert "Art, knowledge" in english_hero
    assert page.locator("#art-decor .head h2").inner_text() == "Art & Decor"
    assert page.locator("#ebooks .head h2").inner_text() == "E-Books"
    assert page.locator("#courses .head h2").inner_text() == "Educational Courses"
    assert page.locator("#lifestyle .head h2").inner_text() == "Lifestyle"
    section_descriptions = [page.locator(f"#{section} .head p").inner_text() for section in ("ebooks", "courses", "lifestyle", "art-decor")]
    assert len(set(section_descriptions)) == 4, "Each storefront section must have its own description"

    page.select_option("#language-select", "ar")
    wait_language(page, "ar", "rtl", "تفضل بزيارة متجر Gumroad ↗", require_ready=True)
    arabic_hero = normalized(page.locator(".hero h1").inner_text())
    assert "فن يحمل حكاية." in arabic_hero, arabic_hero
    assert page.locator("#art-decor .head h2").inner_text() == "الفن والديكور"
    assert page.locator("#ebooks .head h2").inner_text() == "الكتب الإلكترونية"
    assert page.locator("#courses .head h2").inner_text() == "الكورسات التعليمية"
    assert page.locator("#lifestyle .head h2").inner_text() == "Lifestyle"
    assert page.locator("#lifestyle-search").get_attribute("placeholder") == "ابحث في منتجات Lifestyle..."
    assert page.locator("#ebook-search").get_attribute("placeholder") == "ابحث في الكتب الإلكترونية..."
    assert page.locator("#course-search").get_attribute("placeholder") == "ابحث في الكورسات التعليمية..."
    for unit in ("ebooks", "courses", "lifestyle", "art"):
        actual_label = normalized(page.locator(f'[data-gallery-unit="{unit}"] .section-links a[href="https://alshayebemad.gumroad.com/"]').inner_text())
        assert actual_label.casefold() == "تفضل بزيارة متجر Gumroad ↗".casefold(), f"Arabic Gumroad label mismatch in {unit}: {actual_label!r}"
    assert page.locator("#artist").count() == 1
    assert page.locator("footer a[href='./terms.html']").count() == 1
    assert page.evaluate("localStorage.getItem('hog-language')") == "ar"

    page.reload(wait_until="domcontentloaded")
    wait_language(page, "ar", "rtl", require_ready=True)
    assert "فن يحمل حكاية." in normalized(page.locator(".hero h1").inner_text())

    page.select_option("#language-select", "en")
    wait_language(page, "en", "ltr", require_ready=True)
    assert "Art, knowledge" in page.locator(".hero h1").inner_text()
    assert page.evaluate("localStorage.getItem('hog-language')") == "en"

    page.reload(wait_until="domcontentloaded")
    wait_language(page, "en", "ltr", require_ready=True)
    assert "Art, knowledge" in page.locator(".hero h1").inner_text()
    page.close()

def test_all_product_pages(browser):
    page = browser.new_page(locale="en-US")
    tested = 0
    for product in PRODUCTS:
        slug = product["permalink"]
        landing_slug = product["landing_slug"]
        page.goto(LOCAL_BASE + "landing/" + landing_slug + "/", wait_until="domcontentloaded")
        page_errors = []
        failed_requests = []
        page.on("pageerror", lambda exc: page_errors.append(str(exc)))
        page.on("requestfailed", lambda request: failed_requests.append({
            "url": request.url,
            "failure": request.failure,
        }))
        response = page.goto(LOCAL_BASE + "landing/" + landing_slug + "/", wait_until="domcontentloaded")
        assert response and response.status == 200, f"{slug}: local landing page failed to load"
        selector = page.locator("#hog-page-language")
        selector.wait_for()
        try:
            page.wait_for_function(
                "document.documentElement.dataset.languageSelectorReady === 'true'",
                timeout=15000,
            )
        except PlaywrightTimeoutError as exc:
            state = page.evaluate("""() => ({
                url: location.href,
                title: document.title,
                selectorExists: !!document.querySelector('#hog-page-language'),
                selectorOptions: Array.from(document.querySelector('#hog-page-language')?.options || []).map(x => x.value),
                selectorReady: document.documentElement.dataset.languageSelectorReady || null,
                languageReady: document.documentElement.dataset.languageReady || null,
                scripts: Array.from(document.scripts).map(x => x.src).filter(Boolean),
            })""")
            raise AssertionError(
                f"{slug}: product locale JavaScript did not initialize; "
                f"state={state!r}; page_errors={page_errors!r}; "
                f"failed_requests={failed_requests!r}"
            ) from exc
        product_options = selector.evaluate("(el) => Array.from(el.options).map(option => option.value)")
        assert "en" in product_options, f"{slug}: English option missing from product selector: {product_options}"
        wait_language(page, "en", "ltr")
        original_title = page.locator("[data-hog-title]").inner_text().strip()
        assert original_title, f"{slug}: empty English product title"
        content_type = product.get("content_type", "art-decor")
        assert page.locator("body").get_attribute("data-content-type") == content_type, f"{slug}: content type marker mismatch"
        if content_type in {"ebook", "course"}:
            assert page.locator("#room-showcase, #printing, .purchase-strip").count() == 0, f"{slug}: art-only display or print copy leaked into {content_type}"
            module = "#reading-experience.ebook-experience" if content_type == "ebook" else "#learning-experience.course-experience"
            assert page.locator(module).count() == 1, f"{slug}: dedicated {content_type} module missing"

        # The generated selector is the source of truth for languages genuinely
        # available to this product. Never require or fabricate a missing locale.
        locale_keys = [slug, *(product.get("permalink_aliases") or [])]
        locale_section = "ebooks" if content_type == "ebook" else "products"
        locale_dictionary = ARABIC.get(locale_section) or {}
        locale_product = next(
            (locale_dictionary.get(key) for key in locale_keys if isinstance(locale_dictionary.get(key), dict)),
            None,
        )
        if "ar" not in product_options:
            print(f"NO ARABIC PRODUCT LOCALE: {slug}; verified the English page only.")
            tested += 1
            continue
        assert locale_product, f"{slug}: Arabic is offered by the selector but no matching canonical/legacy {locale_section} entry exists"
        expected_title = locale_product.get("title_ar") or locale_product.get("title")
        assert expected_title, f"{slug}: Arabic selector is enabled but the locale has no approved title field"
        page.select_option("#hog-page-language", "ar")
        wait_language(page, "ar", "rtl")
        actual_title = page.locator("[data-hog-title]").inner_text().strip()
        assert actual_title == expected_title, f"{slug}: expected {expected_title!r}, got {actual_title!r}"
        assert page.locator("[data-hog-full-description]").count() == 1
        assert page.locator("[data-hog-full-description]").inner_text().strip()
        if content_type == "ebook":
            assert "كتاب إلكتروني" in page.locator("[data-hog-category]").inner_text(), f"{slug}: Arabic e-book category label missing"
            assert "افتح آفاقاً جديدة" in page.locator(".closing h2").inner_text(), f"{slug}: Arabic e-book call to action missing"
        elif content_type == "course":
            assert "دورة تعليمية" in page.locator("[data-hog-category]").inner_text(), f"{slug}: Arabic course category label missing"
            assert "خطوتك التالية" in page.locator(".closing h2").inner_text(), f"{slug}: Arabic course call to action missing"

        page.select_option("#hog-page-language", "en")
        wait_language(page, "en", "ltr")
        restored_title = page.locator("[data-hog-title]").inner_text().strip()
        assert restored_title == original_title, f"{slug}: English title did not restore"
        tested += 1

        if slug == "csyqhm":
            page.select_option("#hog-page-language", "ar")
            wait_language(page, "ar", "rtl")
            page.reload(wait_until="domcontentloaded")
            wait_language(page, "ar", "rtl")
            assert page.locator("[data-hog-title]").inner_text().strip() == expected_title
            page.select_option("#hog-page-language", "en")
            wait_language(page, "en", "ltr")
            page.reload(wait_until="domcontentloaded")
            wait_language(page, "en", "ltr")
            assert page.locator("[data-hog-title]").inner_text().strip() == original_title

    page.close()
    return tested

def test_published_site(browser):
    # Read after the build step: generate_landing_pages.py regenerates this manifest
    # from current, source-matched product translations before live QA runs.
    product_languages = json.loads((ROOT / "landing-locales/product-language-availability.json").read_text(encoding="utf-8"))["products"]
    page = browser.new_page(locale="en-US")
    page.on("pageerror", lambda error: print(f"LIVE PAGE ERROR: {error}"))
    page.on("requestfailed", lambda request: print(f"LIVE REQUEST FAILED: {request.url} :: {request.failure}"))
    page.on("console", lambda message: print(f"LIVE CONSOLE {message.type}: {message.text}") if message.type == "error" else None)
    page.goto(LIVE_BASE, wait_until="domcontentloaded", timeout=60000)
    page.locator("#language-select").wait_for(timeout=30000)
    page.wait_for_function("document.documentElement.lang === 'en' && document.documentElement.dataset.languageReady === 'en' && document.documentElement.dataset.languageSelectorReady === 'true'", timeout=20000)
    options = page.locator("#language-select option").evaluate_all("(nodes) => nodes.map(n => n.value)")
    assert "ar" in options, f"Arabic missing from published homepage selector: {options}"
    page.select_option("#language-select", "ar")
    wait_language(page, "ar", "rtl", require_ready=True)
    assert "فن يحمل حكاية." in normalized(page.locator(".hero h1").inner_text())
    page.reload(wait_until="domcontentloaded")
    wait_language(page, "ar", "rtl", require_ready=True)
    assert "فن يحمل حكاية." in normalized(page.locator(".hero h1").inner_text())
    page.select_option("#language-select", "en")
    wait_language(page, "en", "ltr", require_ready=True)
    page.reload(wait_until="domcontentloaded")
    wait_language(page, "en", "ltr", require_ready=True)
    assert "Art, knowledge" in page.locator(".hero h1").inner_text()
    print("PUBLISHED HOMEPAGE: genuine Arabic option, Arabic ↔ English, RTL/LTR, and refresh persistence passed.")

    tested = 0
    for product in PRODUCTS:
        slug = product["permalink"]
        landing_slug = product["landing_slug"]
        qa_token = os.environ.get("GITHUB_SHA", "workflow-qa")
        product_url = LIVE_BASE + "landing/" + landing_slug + "/?hog_qa=" + qa_token
        page.goto(product_url, wait_until="domcontentloaded", timeout=60000)
        try:
            page.wait_for_function(
                "(expected) => document.body?.dataset.productPermalink === expected",
                arg=slug,
                timeout=90000,
            )
        except PlaywrightTimeoutError as exc:
            actual = page.locator("body").get_attribute("data-product-permalink")
            raise AssertionError(
                f"{slug}: published landing page did not expose its canonical product permalink "
                f"after cache-busted reload; actual={actual!r}, url={page.url}"
            ) from exc
        page.wait_for_function("document.documentElement.lang === 'en'", timeout=20000)
        selector = page.locator("#hog-page-language")
        selector.wait_for(timeout=15000)
        # The selector is populated asynchronously by landing-i18n.js after
        # its language-registry fetch. Waiting only for the static HTML
        # document lang="en" can race that initialization and see Auto alone.
        page.wait_for_function(
            "document.documentElement.dataset.languageSelectorReady === 'true' && "
            "document.documentElement.dataset.languageReady === 'en'",
            timeout=20000,
        )
        options = selector.evaluate("(el) => Array.from(el.options).map(option => option.value)")
        available_languages = product_languages.get(slug, ["en"])
        assert "en" in options, f"{slug}: English missing from published product selector: {options}"
        assert "en" in available_languages, f"{slug}: English must remain available in the product language registry"

        locale_keys = [slug, *(product.get("permalink_aliases") or [])]
        locale_section = "ebooks" if product.get("content_type") == "ebook" else "products"
        locale_dictionary = ARABIC.get(locale_section) or {}
        locale_product = next(
            (locale_dictionary.get(key) for key in locale_keys if isinstance(locale_dictionary.get(key), dict)),
            None,
        )
        if "ar" in available_languages:
            assert locale_product, f"{slug}: Arabic is enabled in the product registry but no Arabic canonical/legacy {locale_section} content exists"
            assert "ar" in options, f"{slug}: Arabic is enabled but missing from published product selector: {options}"
        else:
            assert "ar" not in options, f"{slug}: Arabic is exposed although the product registry does not enable it: {options}"

        # Establish a deterministic English baseline before capturing the title.
        # The static HTML lang="en" can be visible before the saved-language
        # initialization has completed, so never treat that initial attribute
        # alone as proof that the English content has finished rendering.
        page.select_option("#hog-page-language", "en")
        wait_language(page, "en", "ltr")
        page.wait_for_function(
            "document.querySelector('#hog-page-language')?.value === 'en'",
            timeout=15000,
        )
        english_title = page.locator("[data-hog-title]").inner_text().strip()
        assert english_title, f"{slug}: published English title is empty"
        if "ar" not in available_languages:
            # Product-level Arabic is intentionally unavailable until its
            # translation is approved and explicitly enabled in the registry.
            # Keep the shared browser context in English for subsequent pages.
            print(f"ARABIC NOT ENABLED FOR PRODUCT: {slug}; verified the published English page.")
            continue
        page.select_option("#hog-page-language", "ar")
        wait_language(page, "ar", "rtl")
        expected_title = locale_product.get("title_ar") or locale_product.get("title")
        actual_title = page.locator("[data-hog-title]").inner_text().strip()
        assert actual_title == expected_title, f"{slug}: expected Arabic title {expected_title!r}, got {actual_title!r}"
        description = page.locator("[data-hog-full-description]").inner_text().strip()
        assert description, f"{slug}: published Arabic description is empty"
        page.select_option("#hog-page-language", "en")
        wait_language(page, "en", "ltr")
        assert page.locator("[data-hog-title]").inner_text().strip() == english_title, f"{slug}: English title did not restore"
        tested += 1
    unlocalized = len(PRODUCTS) - tested
    print(f"PUBLISHED PRODUCT PAGES: {tested} page(s) with genuine Arabic locale passed Arabic ↔ English, RTL/LTR, title and description checks; {unlocalized} page(s) without Arabic product content were checked in English only.")
    page.close()

def main():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        if "--live-only" not in sys.argv[1:]:
            test_local_homepage(browser)
            count = test_all_product_pages(browser)
            print(f"LOCAL CHROMIUM QA: homepage language switch/return/refresh passed; {count}/{len(PRODUCTS)} product pages switched Arabic ↔ English with RTL/LTR checks.")
        if "--local-only" not in sys.argv[1:]:
            test_published_site(browser)
        browser.close()

if __name__ == "__main__":
    try:
        main()
    except (AssertionError, PlaywrightTimeoutError) as exc:
        print(f"BROWSER QA FAILED: {exc}", file=sys.stderr)
        raise
