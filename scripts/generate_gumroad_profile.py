#!/usr/bin/env python3
"""Build a self-contained Gumroad profile from the published-product catalogue."""
from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "catalog-data.json"
TEMPLATE = ROOT / "gumroad-profile" / "index.template.html"
OUTPUT = ROOT / "gumroad-profile" / "index.html"
ALLOWED = {"art-decor", "ebook", "course", "lifestyle"}
FEATURED_PERMALINK = "THEAIAGETHECOMPLETEFIVE-BOOKCOLLECTION"
STANDALONE_BOOK_PERMALINK = "THEAIPOWERGAME"


def main() -> None:
    data = json.loads(CATALOG.read_text(encoding="utf-8"))
    products = [p for p in data.get("products", []) if p.get("published") is True]
    if not products:
        raise SystemExit("No published Gumroad products found; refusing to generate an empty profile.")

    mapping = {}
    cards = []
    for product in products:
        permalink = str(product.get("permalink", "")).strip()
        product_id = str(product.get("product_id", "")).strip()
        kind = str(product.get("content_type", "")).strip()
        url = str(product.get("url", "")).strip()
        if not permalink or not product_id or kind not in ALLOWED:
            raise SystemExit(f"Published product lacks a valid product ID/permalink/section: {product.get('name')!r}")
        if product_id in mapping:
            raise SystemExit(f"Duplicate Gumroad product ID in catalogue: {product_id}")
        if not url.startswith("https://alshayebemad.gumroad.com/l/"):
            raise SystemExit(f"Published product has no verified existing Gumroad purchase URL: {product.get('name')!r}")
        price = product.get("price_usd")
        if not isinstance(price, (int, float)) or price < 0:
            raise SystemExit(f"Published product has no valid catalogue price: {product.get('name')!r}")
        # Gumroad live data uses immutable product IDs; its permalink can differ.
        mapping[product_id] = kind
        cards.append({
            "product_id": product_id,
            "name": product.get("name", ""),
            "summary": product.get("summary", ""),
            "permalink": permalink,
            "url": url,
            "cover_url": product.get("cover_url", ""),
            "price_usd": price,
            "currency": product.get("currency", "usd"),
        })

    featured = next((p for p in products if p.get("permalink") == FEATURED_PERMALINK), None)
    if not featured or featured.get("name") != "THE AI AGE — THE COMPLETE FIVE-BOOK COLLECTION":
        raise SystemExit("The approved five-book collection is missing or has an unexpected name.")
    if not isinstance(featured.get("price_usd"), (int, float)) or featured.get("price_usd") < 0:
        raise SystemExit("The five-book collection has no valid catalogue price.")

    standalone = next((p for p in products if p.get("permalink") == STANDALONE_BOOK_PERMALINK), None)
    if not standalone or standalone.get("content_type") != "ebook":
        raise SystemExit("THE AI POWER GAME must remain present as a standalone Books & Publications product.")

    html = TEMPLATE.read_text(encoding="utf-8")
    html = html.replace("__SECTION_MAP__", json.dumps(mapping, ensure_ascii=False, separators=(",", ":")))
    safe_cards = json.dumps(cards, ensure_ascii=False, separators=(",", ":"))
    safe_cards = safe_cards.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    html = html.replace("__GUMROAD_PRODUCTS__", safe_cards)
    if "__SECTION_MAP__" in html or "__GUMROAD_PRODUCTS__" in html:
        raise SystemExit("A generated profile data placeholder remains unresolved.")
    OUTPUT.write_text(html, encoding="utf-8")
    print(f"Generated a self-contained profile for {len(cards)} published products across {len(set(mapping.values()))} sections.")


if __name__ == "__main__":
    main()
