#!/usr/bin/env python3
"""Browser QA for Gumroad product landing localization using the gallery locale data."""
import argparse
import difflib
import json
import re
import unicodedata
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
BASE="http://127.0.0.1:8000/gumroad-landings"
CAT=json.loads((ROOT/"catalog-data.json").read_text(encoding="utf-8"))
COPY=json.loads((ROOT/"ebook-copy.json").read_text(encoding="utf-8"))
REG=json.loads((ROOT/"locales/languages.json").read_text(encoding="utf-8"))["languages"]
REG_BY_CODE={x["code"]:x for x in REG}
I18N=(ROOT/"assets/i18n.js").read_text(encoding="utf-8")
match=re.search(r"const M=(\{[\s\S]*?\});\nconst map=",I18N)
if not match: raise SystemExit("Canonical English UI dictionary not found")
CANONICAL=json.loads(match.group(1))
EN_UI=CANONICAL.get("en",{})

def check(value,message):
    if not value: raise AssertionError(message)

def normalize_cta(value):
    # The landing-page CSS renders purchase labels in uppercase. Some scripts,
    # notably Greek, drop tonos when uppercased; compare CTA text without case
    # or combining-diacritic differences while preserving the displayed copy.
    folded=unicodedata.normalize("NFKD", " ".join(value.split()).casefold())
    return "".join(char for char in folded if not unicodedata.combining(char))

def expected_copy(product,code):
    key=product["permalink"]
    if product.get("content_type")=="ebook" and key in COPY:
        if code=="en": return COPY[key]["en"]["overview"]
        locale=json.loads((ROOT/"locales"/(code+".json")).read_text(encoding="utf-8"))
        return locale.get("ebooks",{}).get(key,{}).get("overview","")
    if code=="en":
        return product.get("summary","")
    locale=json.loads((ROOT/"locales"/(code+".json")).read_text(encoding="utf-8"))
    translated=locale.get("products") or {}
    aliases=[key,*(product.get("permalink_aliases") or [])]
    item=next((translated.get(alias) for alias in aliases if isinstance(translated.get(alias),dict)),None)
    if item is None: raise KeyError(f"No product translation found for {key} or aliases {aliases}")
    return item["summary"]

def expected_full_copy(product,code):
    key=product["permalink"]
    if product.get("content_type")=="ebook" and key in COPY:
        if code=="en": source=COPY[key]["en"]
        else:
            locale=json.loads((ROOT/"locales"/(code+".json")).read_text(encoding="utf-8"))
            source=locale.get("ebooks",{}).get(key,{})
        paragraphs=[source.get("strapline",""),source.get("overview","")]
        for field in ("explore","takeaways"):
            values=source.get(field) or []
            if values: paragraphs.append("\\n".join("• "+str(value) for value in values))
        if source.get("audience"): paragraphs.append(source["audience"])
        if source.get("cta"): paragraphs.append(source["cta"])
        return "\\n\\n".join(value for value in paragraphs if value)
    if code=="en":
        from localization_source import landing_translation_fields
        return landing_translation_fields(product).get("full_description","")
    locale=json.loads((ROOT/"locales"/(code+".json")).read_text(encoding="utf-8"))
    translated=locale.get("products") or {}
    aliases=[key,*(product.get("permalink_aliases") or [])]
    item=next((translated.get(alias) for alias in aliases if isinstance(translated.get(alias),dict)),None)
    if item is None: raise KeyError(f"No full product translation found for {key} or aliases {aliases}")
    return item.get("full_description","")

def main():
    parser=argparse.ArgumentParser(description="Targeted browser QA for Gumroad landing localization")
    parser.add_argument("--product", help="Optional single product permalink")
    parser.add_argument("--language", help="Optional single language code; omit to test every available language")
    parser.add_argument("--require-language", action="append", default=[], help="Fail unless this language is available for the selected product; may be repeated.")
    parser.add_argument("--url", help="Test a published Gumroad landing URL instead of the local generated file.")
    args=parser.parse_args()
    products=[]
    permalinks=[args.product] if args.product else ["wydjxz"]
    for permalink in permalinks:
        product=next((x for x in CAT["products"] if permalink.casefold() in {str(v).casefold() for v in [x.get("permalink"),x.get("product_id"),*(x.get("permalink_aliases") or [])] if v}),None)
        if product is None:
            raise SystemExit(f"No catalogue product matches permalink, alias, or ID {permalink!r}")
        products.append(product)
    with sync_playwright() as p:
        browser=p.chromium.launch()
        for product in products:
            slug=product.get("landing_slug") or product["name"].lower().replace(" ","-")
            page=browser.new_page(viewport={"width":1440,"height":1000})
            errors=[]
            page.on("pageerror",lambda exc:errors.append(str(exc)))
            page.goto(args.url or f"{BASE}/{slug}/landing.html",wait_until="networkidle")
            page.locator("#lang").wait_for()
            options=page.locator("#lang option").evaluate_all("(nodes)=>nodes.map(x=>x.value)")
            available_data_codes=page.evaluate("()=>Object.keys(DATA.translations||{})")
            offered_codes=[code for code in options if code!="auto"]
            check("en" in offered_codes,f"{product['permalink']}: English missing: {options}")
            check(set(offered_codes)==set(available_data_codes),f"{product['permalink']}: language selector does not match available product translations: options={offered_codes}, data={available_data_codes}")
            missing_required=sorted(set(args.require_language)-set(options))
            check(not missing_required,f"{product['permalink']}: required product languages are missing: {missing_required}; offered={options}")
            selected_codes=[args.language] if args.language else [code for code in options if code!="auto"]
            for code in selected_codes:
                check(code in options, f"{product['permalink']}: requested language {code} is not offered; options={options}")
                expected=expected_copy(product,code)
                page.select_option("#lang",code)
                entry=REG_BY_CODE.get(code,{"rtl":False})
                direction="rtl" if entry.get("rtl") else "ltr"
                try:
                    page.wait_for_function("(x)=>document.documentElement.lang===x[0]&&document.documentElement.dir===x[1]&&document.getElementById('summary').textContent===x[2]",arg=[code,direction,expected],timeout=5000)
                except Exception:
                    state=page.evaluate("(code) => ({selected:document.querySelector('#lang')?.value, options:Array.from(document.querySelectorAll('#lang option')).map(x=>x.value), htmlLang:document.documentElement.lang, htmlDir:document.documentElement.dir, summary:document.getElementById('summary')?.textContent, dataHasLanguage:typeof DATA!=='undefined'&&Boolean(DATA.translations&&DATA.translations[code]), dataSummary:typeof DATA!=='undefined'?DATA.translations?.[code]?.summary:null, readyState:document.readyState})",code)
                    print(f"DIAGNOSTIC {product['permalink']}/{code}: expected={expected!r}")
                    print(f"DIAGNOSTIC {product['permalink']}/{code}: browser_state={json.dumps(state,ensure_ascii=False)}")
                    print(f"DIAGNOSTIC {product['permalink']}/{code}: page_errors={errors!r}")
                    raise
                actual=page.locator("#summary").inner_text()
                if actual!=expected:
                    print(f"DIAGNOSTIC {product['permalink']}/{code}: expected={expected!r}")
                    print(f"DIAGNOSTIC {product['permalink']}/{code}: actual={actual!r}")
                    print("DIAGNOSTIC unified diff (source -> rendered):")
                    print("\\n".join(difflib.unified_diff(expected.splitlines(),actual.splitlines(),fromfile="locale-source",tofile="rendered-page",lineterm="")))
                normalize=lambda value: " ".join(value.split())
                check(normalize(actual)==normalize(expected),f"{product['permalink']}/{code}: product summary differs from gallery locale source after whitespace normalization")
                check(len(actual.strip())>=20 and actual.strip() not in (".","..","..."),f"{product['permalink']}/{code}: placeholder summary leaked")
                check("nnnnnn" not in page.locator("body").inner_text().lower(),f"{product['permalink']}/{code}: repeated-character corruption leaked")
                if "THE AI AGE" in product.get("name","").upper():
                    if code=="bn":
                        check(any(term in expected for term in ("এআই","কৃত্রিম বুদ্ধিমত্তা","AI")) and "বই" in expected,
                              f"{product['permalink']}/{code}: Bengali summary is not semantically about the AI book collection")
                    if code=="ar":
                        check(any(term in expected for term in ("الذكاء الاصطناعي","ذكاء اصطناعي")) and "كتب" in expected,
                              f"{product['permalink']}/{code}: Arabic summary is not semantically about the AI book collection")
                description_text=(page.locator("#fullDescription").text_content() or "").strip()
                expected_full=expected_full_copy(product,code).strip()
                check(bool(expected_full),f"{product['permalink']}/{code}: locale source has no full product description")
                check(" ".join(description_text.split())==" ".join(expected_full.split()),
                      f"{product['permalink']}/{code}: rendered full description differs from the locale source")
                description_lines=[line.strip() for line in description_text.splitlines() if line.strip()]
                check(bool(description_lines),f"{product['permalink']}/{code}: full product description is empty")
                check(description_lines[0].casefold() not in ("share","compartir","partager","поделиться"),f"{product['permalink']}/{code}: Gumroad Share control leaked into description")
                locale_ui=json.loads((ROOT/"locales"/(code+".json")).read_text(encoding="utf-8"))["ui"] if code!="en" else EN_UI
                expected_buy=locale_ui.get("landingBuy")
                actual_buy=page.locator("#buy").inner_text().strip()
                check(bool(expected_buy) and normalize_cta(actual_buy)==normalize_cta(expected_buy), f"{product['permalink']}/{code}: localized purchase CTA mismatch (expected={expected_buy!r}, actual={actual_buy!r})")
            if not args.language or args.language=="en":
                page.select_option("#lang","en")
                page.wait_for_function("document.documentElement.lang==='en'&&document.documentElement.dir==='ltr'")
                check(page.locator("#summary").inner_text()==expected_copy(product,"en"),f"{product['permalink']}: English copy did not restore")
            check(not errors,f"{product['permalink']}: browser errors: {errors}")
            print(f"PASS {product['permalink']}: {len(options)-1} validated language options, matching gallery copy, CTA, RTL/LTR, and no corrupted text")
            page.close()
        if not args.product and not args.language:
            auto=browser.new_page(locale="ar-EG")
            auto.goto(f"{BASE}/{slug}/landing.html",wait_until="networkidle")
            auto.locator("#lang").wait_for(state="attached")
            auto_options=auto.locator("#lang option").evaluate_all("(nodes)=>nodes.map(x=>x.value)")
            expected_auto="ar" if "ar" in auto_options else "en"
            expected_dir="rtl" if expected_auto=="ar" else "ltr"
            auto.wait_for_function("(x)=>document.documentElement.lang===x[0]&&document.documentElement.dir===x[1]",arg=[expected_auto,expected_dir])
            check(auto.locator("#lang").input_value()==expected_auto,f"Browser-language auto detection did not respect available product locales: expected={expected_auto}, options={auto_options}")
            auto.select_option("#lang",expected_auto)
            auto.reload(wait_until="networkidle")
            auto.wait_for_function("(x)=>document.documentElement.lang===x[0]&&document.documentElement.dir===x[1]",arg=[expected_auto,expected_dir])
            print(f"PASS browser-language detection and saved preference: {expected_auto}")
        browser.close()

if __name__=="__main__":
    main()
