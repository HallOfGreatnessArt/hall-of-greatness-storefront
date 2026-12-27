#!/usr/bin/env python3
"""Build landing-page language availability from the gallery's existing locales.

The shared locales/ directory is a read-only source. This script writes only
landing-locales/languages.json and landing-locales/product-language-availability.json.
Arabic availability is preserved from the existing landing manifest.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LANDING = ROOT / "landing-locales"
SOURCE_REGISTRY = json.loads((ROOT / "locales" / "languages.json").read_text(encoding="utf-8"))
CATALOG = json.loads((ROOT / "catalog-data.json").read_text(encoding="utf-8"))
OLD_MANIFEST_PATH = LANDING / "product-language-availability.json"
OLD_MANIFEST = json.loads(OLD_MANIFEST_PATH.read_text(encoding="utf-8"))
OLD_PRODUCTS = OLD_MANIFEST.get("products", {})

REQUIRED_UI = (
    "landingLanguage", "landingBuy", "landingDelivery", "landingStory",
    "landingStoryHeading", "landingDetails", "landingDetailsHeading",
    "landingPurchaseHeading",
)
EBOOK_REQUIRED = (
    "title", "subtitle", "strapline", "overview", "audience",
    "format", "structure", "delivery", "cta",
)
PRODUCT_REQUIRED = ("title", "summary", "full_description")


def load_locale(code: str) -> dict:
    path = ROOT / "locales" / f"{code}.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    if not isinstance(data, dict):
        return {}
    ui = data.get("ui") or {}
    if not all(isinstance(ui.get(key), str) and ui[key].strip() for key in REQUIRED_UI):
        return {}
    return data


def entry_for(section: object, keys: list[str]) -> dict:
    if not isinstance(section, dict):
        return {}
    for key in keys:
        item = section.get(key)
        if isinstance(item, dict):
            return item
    return {}


def complete_entry(item: dict, is_ebook: bool) -> bool:
    required = EBOOK_REQUIRED if is_ebook else PRODUCT_REQUIRED
    if not all(isinstance(item.get(key), str) and item[key].strip() for key in required):
        return False
    if is_ebook:
        return all(
            isinstance(item.get(key), list) and len(item[key]) > 0
            and all(isinstance(value, str) and value.strip() for value in item[key])
            for key in ("explore", "takeaways", "package")
        )
    return True


def build():
    languages = []
    locale_cache = {}
    for language in SOURCE_REGISTRY.get("languages", []):
        code = language.get("code")
        if not code or language.get("available") is not True:
            continue
        if code == "en":
            languages.append({
                "code": "en", "name": language.get("name", "English"),
                "rtl": False, "available": True,
            })
            continue
        data = load_locale(code)
        if not data:
            continue
        locale_cache[code] = data
        languages.append({
            "code": code, "name": language.get("name", code),
            "rtl": bool(language.get("rtl", False)), "available": True,
        })

    if not languages or languages[0]["code"] != "en":
        raise SystemExit("Gallery locale registry must provide English as the first fallback language.")

    availability = {}
    aliases = {}
    published = [p for p in CATALOG.get("products", []) if p.get("published") is True]
    for product in published:
        permalink = product["permalink"]
        keys = list(dict.fromkeys([permalink, *(product.get("permalink_aliases") or [])]))
        aliases[permalink] = [key for key in keys if key != permalink]
        is_ebook = product.get("content_type") == "ebook"
        section = "ebooks" if is_ebook else "products"
        codes = ["en"]

        for language in languages:
            code = language["code"]
            if code == "en":
                continue
            if code == "ar":
                # Keep the currently approved landing-page Arabic coverage intact.
                if "ar" in OLD_PRODUCTS.get(permalink, []):
                    codes.append("ar")
                continue
            data = locale_cache.get(code) or {}
            item = entry_for(data.get(section), keys)
            if item and complete_entry(item, is_ebook):
                codes.append(code)
        availability[permalink] = codes

    return (
        {"scope": "product landing pages only",
         "source": "read-only locales/languages.json and locales/<code>.json",
         "languages": languages},
        {"version": 2, "products": availability, "aliases": aliases,
         "notes": "Landing-page availability is derived from matching product/ebook entries in the shared gallery locales. English is the fallback. Arabic availability is preserved from the previous landing manifest; shared locale files are read-only."},
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true",
                        help="Check generated landing manifests without writing.")
    args = parser.parse_args()
    registry, manifest = build()
    outputs = (
        (LANDING / "languages.json", registry),
        (LANDING / "product-language-availability.json", manifest),
    )
    for path, expected in outputs:
        content = json.dumps(expected, ensure_ascii=False, indent=2) + "\n"
        if args.check:
            try:
                actual = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                raise SystemExit(f"{path.name} is missing or invalid: {exc}")
            if actual != expected:
                raise SystemExit(f"{path.name} is stale; run this script without --check.")
        else:
            path.write_text(content, encoding="utf-8")
    print(f"Landing locale registry and availability generated for {len(registry['languages'])} exact language codes and {len(manifest['products'])} published pages.")


if __name__ == "__main__":
    main()
