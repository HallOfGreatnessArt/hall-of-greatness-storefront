#!/usr/bin/env python3
"""Build landing-only availability from explicitly editorially approved copy.

Arabic is read directly from locales/ar.json and is never modified. All other
candidate locales live in landing-locales/. Machine-generated candidates are
not buyer-visible until an editor marks UI and each product/ebook entry as
editorially-reviewed after review.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LANDING = ROOT / "landing-locales"
REGISTRY = json.loads((LANDING / "languages.json").read_text(encoding="utf-8"))
CATALOG = json.loads((ROOT / "catalog-data.json").read_text(encoding="utf-8"))
EBOOKS = json.loads((ROOT / "ebook-copy.json").read_text(encoding="utf-8"))
UI_SOURCE = (ROOT / "assets" / "i18n.js").read_text(encoding="utf-8")
match = re.search(r"const M=(\{[\s\S]*?\});\nconst map=", UI_SOURCE)
if not match:
    raise SystemExit("Cannot locate canonical English UI dictionary.")
EN_UI = json.loads(match.group(1)).get("en", {})
REQUIRED_UI = {key: value for key, value in EN_UI.items() if key.startswith("landing")}

def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()

def safe(value, minimum):
    return (
        isinstance(value, str) and minimum <= len(value.strip()) <= 12000
        and "\ufffd" not in value
        and not re.search(r"(.)\1{5,}", value, re.I)
        and not re.search(r"add to wishlist|powered by gumroad|more from this creator|explore our collection|translation missing|lorem ipsum", value, re.I)
    )

def find_entry(section, keys):
    source = section if isinstance(section, dict) else {}
    return next((source[key] for key in keys if isinstance(source.get(key), dict)), {})

published = [p for p in CATALOG.get("products", []) if p.get("published") is True]
availability = {}
aliases = {}
legacy_manifest = json.loads((ROOT / "locales" / "product-language-availability.json").read_text(encoding="utf-8"))
legacy_products = legacy_manifest.get("products", {})
cache = {}
for product in published:
    permalink = product["permalink"]
    keys = list(dict.fromkeys([permalink, *(product.get("permalink_aliases") or [])]))
    aliases[permalink] = [key for key in keys if key != permalink]
    is_ebook = product.get("content_type") == "ebook"
    ebook_key = next((key for key in keys if key in EBOOKS), None) if is_ebook else None
    source_fields = {key: product.get(key) for key in ("summary", "full_description", "category") if product.get(key)}
    source_fields["product_details"] = product.get("product_details") or {}
    product_hash = digest(source_fields)
    ebook_hash = digest(EBOOKS[ebook_key].get("en", {})) if ebook_key else None
    codes = ["en"]
    for language in REGISTRY.get("languages", []):
        code = language.get("code")
        if not code or code == "en" or language.get("available") is False:
            continue
        # Preserve established Arabic availability from the shared manifest.
        # The Arabic locale and shared manifest are read-only inputs.
        if code == "ar":
            if "ar" in legacy_products.get(permalink, []):
                codes.append("ar")
            continue
        if code not in cache:
            path = ROOT / "landing-locales" / f"{code}.json"
            try:
                cache[code] = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                cache[code] = {}
        data = cache[code]
        ui = data.get("ui") or {}
        ui_ok = (
            data.get("_ui_reviewed") is True
            and data.get("_ui_translation_status") == "editorially-reviewed"
            and all(safe(ui.get(key), 2) and ui[key] != EN_UI.get(key) for key in REQUIRED_UI)
            and data.get("_ui_source_hash") == digest(REQUIRED_UI)
        )
        if not ui_ok:
            continue
        if ebook_key:
            item = find_entry(data.get("ebooks"), keys)
            required = {"title": 1, "subtitle": 8, "strapline": 8, "overview": 80, "audience": 30, "cta": 8, "format": 8, "structure": 3, "delivery": 8}
            content_ok = (
                item.get("_source_hash") == ebook_hash
                and item.get("_translation_status") == "editorially-reviewed"
                and all(safe(item.get(field), minimum) for field, minimum in required.items())
                and all(isinstance(item.get(field), list) and len(item[field]) == len(EBOOKS[ebook_key].get("en", {}).get(field, [])) and all(safe(v, 10) for v in item[field]) for field in ("explore", "takeaways", "package"))
            )
        else:
            item = find_entry(data.get("products"), keys)
            content_ok = (
                item.get("_source_hash") == product_hash
                and item.get("_translation_status") == "editorially-reviewed"
                and safe(item.get("summary"), 20)
                and safe(item.get("full_description"), 40)
                and safe(item.get("title"), 1)
            )
        if content_ok:
            codes.append(code)
    availability[permalink] = codes

result = {"version": 1, "products": availability, "aliases": aliases,
          "notes": "Landing-page-only manifest. Only English and explicitly editorially-reviewed, source-matched translations are exposed. Arabic is read-only from locales/ar.json."}
output = LANDING / "product-language-availability.json"
content = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
parser = argparse.ArgumentParser()
parser.add_argument("--check", action="store_true", help="Fail if the checked-in manifest differs; do not write.")
args = parser.parse_args()
if args.check:
    try:
        current = json.loads(output.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"Landing locale availability manifest is missing or invalid: {exc}")
    expected_products = set(availability)
    if set((current.get("products") or {}).keys()) != expected_products:
        raise SystemExit("Landing locale manifest product keys do not match the published catalog.")
    if current.get("products") != availability:
        raise SystemExit("Landing locale availability differs from the reviewed source-of-truth inputs.")
    if current.get("aliases") != aliases:
        raise SystemExit("Landing locale alias map differs from the published catalog.")
    print(f"Landing locale manifest is current for {len(published)} products.")
else:
    output.write_text(content, encoding="utf-8")
    print(f"Generated isolated landing locale manifest for {len(published)} products.")
