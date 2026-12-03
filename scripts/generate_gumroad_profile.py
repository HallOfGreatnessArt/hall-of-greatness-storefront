#!/usr/bin/env python3
"""Build the Gumroad custom profile page from the verified storefront catalogue."""
from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "catalog-data.json"
TEMPLATE = ROOT / "gumroad-profile" / "index.template.html"
OUTPUT = ROOT / "gumroad-profile" / "index.html"
ALLOWED = {"art-decor", "ebook", "course", "digital-lifestyle"}

def main() -> None:
    data = json.loads(CATALOG.read_text(encoding="utf-8"))
    products = [p for p in data.get("products", []) if p.get("published") is True]
    if not products:
        raise SystemExit("No published Gumroad products found; refusing to generate an empty profile.")
    mapping = {}
    for product in products:
        permalink = str(product.get("permalink", "")).strip()
        kind = str(product.get("content_type", "")).strip()
        if not permalink or kind not in ALLOWED:
            raise SystemExit(f"Published product lacks a valid permalink/section: {product.get('name')!r}")
        if permalink in mapping:
            raise SystemExit(f"Duplicate product permalink in catalogue: {permalink}")
        mapping[permalink] = kind
    featured = next((p for p in products if p.get("permalink") == "wydjxz"), None)
    if not featured or featured.get("name") != "THE AI AGE — THE COMPLETE FIVE-BOOK COLLECTION":
        raise SystemExit("The approved five-book collection is missing or has an unexpected name.")
    if featured.get("price_usd") != 15.0:
        raise SystemExit("The five-book collection price changed; review before publishing.")
    html = TEMPLATE.read_text(encoding="utf-8").replace(
        "__SECTION_MAP__", json.dumps(mapping, ensure_ascii=False, separators=(",", ":"))
    )
    if "__SECTION_MAP__" in html or "THE AI POWER GAME" in html:
        raise SystemExit("Template placeholder unresolved or obsolete standalone book text found.")
    OUTPUT.write_text(html, encoding="utf-8")
    print(f"Generated Gumroad profile page for {len(products)} published products across {len(set(mapping.values()))} sections.")

if __name__ == "__main__":
    main()
