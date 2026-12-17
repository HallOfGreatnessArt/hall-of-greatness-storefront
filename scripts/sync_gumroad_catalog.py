#!/usr/bin/env python3
"""Read published Gumroad products and synchronize the storefront catalogue.

This script is read-only against Gumroad. It imports newly published products
and refreshes source-owned content, verified USD prices, and tags for known
products. It never writes products, prices, files, publication state, or account
settings back to Gumroad.
"""
from __future__ import annotations

import datetime as dt
import html
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import quote, urljoin, urlparse

ROOT = Path(__file__).resolve().parents[1]
CATALOG_PATH = ROOT / "catalog-data.json"
API_URL = "https://api.gumroad.com/v2/products"
USER_API_URL = "https://api.gumroad.com/v2/user"
EXPECTED_STORE_HOST = "alshayebemad.gumroad.com"
STORE_BASE = "https://alshayebemad.gumroad.com/l/"


def clean_text(value: object) -> str:
    text = html.unescape(str(value or ""))
    text = re.sub(r"<(script|style)\b[^>]*>.*?</\1>", " ", text, flags=re.I | re.S)
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def slugify(value: str) -> str:
    value = value.lower().replace("&", " and ")
    value = re.sub(r"[^a-z0-9]+", "-", value).strip("-")
    return value or "new-artwork"


def infer_category(product: dict) -> str:
    haystack = " ".join([
        str(product.get("name", "")),
        str(product.get("description", "")),
        " ".join(map(str, product.get("tags") or [])),
    ]).lower()

    if any(word in haystack for word in (
        "coptic", "egypt", "egyptian", "nile", "pharaoh", "roman",
        "ancient", "heritage", "civilization", "temple",
    )):
        return "Heritage"
    if any(word in haystack for word in (
        "human", "humanity", "compassion", "generation", "love", "bond",
        "child", "mother", "family", "earth", "shelter", "hands",
        "tenderness", "legacy", "hope", "friendship", "tree",
    )):
        return "Humanity"
    if any(word in haystack for word in (
        "elegance", "serenity", "stillness", "peace", "golden", "luxury",
        "abstract", "meditation", "celestial", "garden", "silence",
        "marble", "calm", "grace",
    )):
        return "Elegance"
    return "Global"


def extract_full_description(product: dict) -> str:
    """Convert Gumroad's HTML description into readable, paragraph-preserving text."""
    description = html.unescape(str(product.get("description") or ""))
    description = re.sub(r"<(script|style)\b[^>]*>.*?</\1>", " ", description, flags=re.I | re.S)
    description = re.sub(r"<\s*br\s*/?\s*>|</\s*(p|div|li|h[1-6])\s*>", "\n", description, flags=re.I)
    description = re.sub(r"<[^>]+>", " ", description)
    lines = [re.sub(r"\s+", " ", line).strip() for line in description.splitlines()]
    return "\n\n".join(line for line in lines if line)


def extract_summary(product: dict) -> str:
    summary = clean_text(product.get("summary") or product.get("custom_summary"))
    if summary and summary not in {".", "-", "—"}:
        return summary
    description = extract_full_description(product)
    blocks = [clean_text(part) for part in description.split("\n\n")]
    blocks = [part for part in blocks if len(part) >= 35]
    if blocks:
        return blocks[0][:420]
    return ""


def extract_cover(product: dict) -> str:
    for key in ("thumbnail_url", "cover_url", "preview_url"):
        value = product.get(key)
        if isinstance(value, str) and value.startswith("https://"):
            return value
    covers = product.get("covers") or []
    if covers and isinstance(covers[0], dict):
        value = covers[0].get("url")
        if isinstance(value, str) and value.startswith("https://"):
            return value
    return ""


def extract_permalink(product: dict) -> str:
    # Gumroad's canonical permalink is the stable product identity used by
    # catalogue records and locale files. A public /l/ URL may contain a
    # custom checkout alias, so use it only when the canonical field is absent.
    value = product.get("permalink")
    if value:
        return str(value).strip().strip("/")
    value = product.get("custom_permalink")
    if value:
        return str(value).strip().strip("/")
    for key in ("short_url", "url"):
        value = product.get(key)
        if isinstance(value, str):
            path = urlparse(value).path.rstrip("/")
            if "/l/" in path:
                return path.split("/l/", 1)[1]
    return ""


def product_url(product: dict, permalink: str) -> str:
    for key in ("short_url", "url"):
        value = product.get(key)
        if isinstance(value, str) and value.startswith("https://"):
            return value
    return STORE_BASE + permalink


def product_identity_url(value: object) -> str:
    """Return a stable Gumroad product path for duplicate detection."""
    if not isinstance(value, str) or not value.startswith("https://"):
        return ""
    parsed = urlparse(value)
    host = (parsed.hostname or "").lower()
    if host == "gumroad.com" or host.endswith(".gumroad.com"):
        return parsed.path.rstrip("/").lower()
    return ""



def normalize_gumroad_tags(value: object) -> list[str]:
    if not isinstance(value, list):
        return []
    result = []
    for item in value:
        if isinstance(item, dict):
            item = item.get("name")
        if isinstance(item, str) and item.strip():
            tag = item.strip().lower().replace("_", "-").replace(" ", "-")
            if tag not in result:
                result.append(tag)
    return result


def price_in_usd(product: dict) -> float:
    currency = str(product.get("currency") or "usd").lower()
    if currency != "usd":
        raise ValueError(f"unsupported currency {currency!r}; storefront pricing is currently USD")
    raw = product.get("price_cents", product.get("price"))
    if raw is None:
        raise ValueError("Gumroad API response has no price/price_cents field")
    return round(float(raw) / 100.0, 2)


def build_record(product: dict, used_slugs: set[str]) -> dict:
    name = clean_text(product.get("name"))
    permalink = extract_permalink(product)
    cover = extract_cover(product)
    summary = extract_summary(product)
    if not name or not permalink or not cover or not summary:
        missing = [label for label, value in (
            ("name", name), ("permalink", permalink), ("cover image", cover), ("summary/description", summary)
        ) if not value]
        raise ValueError(f"{name or 'Unnamed product'}: missing {', '.join(missing)}")
    if product.get("published") is not True:
        raise ValueError("product is not published")

    base = slugify(name)
    slug = base
    if slug in used_slugs:
        slug = f"{base}-{slugify(permalink)}"
    if slug in used_slugs:
        raise ValueError(f"could not create a unique landing slug for {name}")

    is_bundle = bool(product.get("is_bundle", False))
    bundle_contents = product.get("bundle_contents") or product.get("bundle_products")
    if is_bundle and not (isinstance(bundle_contents, list) and bundle_contents):
        raise ValueError("bundle contents were not supplied by the product-list response; skipping until verified")
    record = {
        "name": name,
        "product_id": str(product.get("id") or ""),
        "price_usd": price_in_usd(product),
        "url": product_url(product, permalink),
        "permalink": permalink,
        "published": True,
        "is_bundle": is_bundle,
        "pay_what_you_want": (
            bool(product.get("customizable_price", product.get("pay_what_you_want")))
            if product.get("customizable_price", product.get("pay_what_you_want")) is not None
            else None
        ),
        "currency": str(product.get("currency") or "").lower(),
        "category": infer_category(product),
        "landing_slug": slug,
        "cover_url": cover,
        "summary": summary,
        "full_description": extract_full_description(product) or summary,
    }
    incoming_details = extract_product_details(product)
    if incoming_details is not None:
        record["product_details"] = incoming_details
    incoming_tags = normalize_gumroad_tags(product.get("tags"))
    if incoming_tags:
        record["tags"] = incoming_tags
    if is_bundle:
        record["bundle_contents"] = [
            item.get("permalink") if isinstance(item, dict) else str(item)
            for item in bundle_contents
        ]
    return record


def verify_connected_store(token: str) -> None:
    """Fail closed unless the read-only token belongs to the intended Gumroad store."""
    request = urllib.request.Request(
        USER_API_URL,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/json",
            "User-Agent": "HALL-OF-GREATNESS-storefront-sync/1.0",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (urllib.error.HTTPError, urllib.error.URLError) as exc:
        raise RuntimeError(f"Could not verify the connected Gumroad account: {exc}") from exc
    user = payload.get("user") if payload.get("success") is True else None
    profile_url = str((user or {}).get("url") or "").strip()
    host = (urlparse(profile_url).hostname or "").lower()
    if host != EXPECTED_STORE_HOST:
        raise RuntimeError(
            "Gumroad token account mismatch. Refusing to import or synchronize tags; "
            f"expected {EXPECTED_STORE_HOST}, received {host or 'no verifiable profile URL'}."
        )
    print(f"Verified read-only Gumroad account: {EXPECTED_STORE_HOST}")


def fetch_products(token: str) -> list[dict]:
    """Fetch every product page; Gumroad returns only the first ten by default."""
    url = API_URL
    products: list[dict] = []
    visited: set[str] = set()
    max_pages = 100
    for page_number in range(1, max_pages + 1):
        if url in visited:
            raise RuntimeError(f"Gumroad product pagination loop detected at {url}")
        visited.add(url)
        parsed = urlparse(url)
        if parsed.scheme != "https" or parsed.hostname != "api.gumroad.com" or not parsed.path.startswith("/v2/products"):
            raise RuntimeError(f"Refusing unexpected Gumroad pagination URL: {url}")
        request = urllib.request.Request(url, headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/json",
            "User-Agent": "HALL-OF-GREATNESS-storefront-sync/1.0",
        })
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")[:500]
            raise RuntimeError(f"Gumroad API returned HTTP {exc.code}: {body}") from exc
        except urllib.error.URLError as exc:
            raise RuntimeError(f"Could not reach Gumroad API: {exc}") from exc
        if payload.get("success") is not True:
            raise RuntimeError(f"Gumroad API did not confirm success on page {page_number}: {payload}")
        page_products = payload.get("products")
        if not isinstance(page_products, list):
            raise RuntimeError(f"Gumroad API response page {page_number} did not contain a products list")
        products.extend(page_products)
        next_page_url = payload.get("next_page_url")
        if not next_page_url:
            print(f"Fetched {len(products)} Gumroad products across {page_number} page(s).")
            return products
        url = urljoin("https://api.gumroad.com", str(next_page_url))
    raise RuntimeError(f"Gumroad product pagination exceeded the safety limit of {max_pages} pages.")


def fetch_product_details(token: str, product_id: str) -> dict:
    """Fetch the canonical single-product record, including summary and additional details."""
    if not re.fullmatch(r"[A-Za-z0-9_=-]+", str(product_id or "")):
        raise ValueError(f"Invalid Gumroad product id: {product_id!r}")
    url = API_URL + "/" + quote(str(product_id), safe="")
    request = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {token}",
        "Accept": "application/json",
        "User-Agent": "HALL-OF-GREATNESS-storefront-sync/1.0",
    })
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")[:500]
        raise RuntimeError(f"Gumroad product detail request returned HTTP {exc.code}: {body}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Could not fetch Gumroad product details for {product_id}: {exc}") from exc
    if payload.get("success") is not True or not isinstance(payload.get("product"), dict):
        raise RuntimeError(f"Gumroad did not confirm product details for {product_id}: {payload}")
    detail = payload["product"]
    returned_id = str(detail.get("id") or "")
    if returned_id and returned_id != str(product_id):
        raise RuntimeError(f"Gumroad returned a mismatched product id for {product_id}")
    return detail


def enrich_products_with_details(token: str, products: list[dict]) -> list[dict]:
    """Merge each list record with its authoritative single-product API response."""
    enriched = []
    for product in products:
        product_id = str(product.get("id") or "")
        if not product_id:
            raise RuntimeError(f"Cannot retrieve complete Gumroad details for {product.get('name') or 'unnamed product'}: missing product id")
        detail = fetch_product_details(token, product_id)
        enriched.append({**product, **detail})
    print(f"Fetched canonical Gumroad details for {len(enriched)} product(s).")
    return enriched


def extract_product_details(product: dict) -> dict | None:
    """Normalize Gumroad additional_details into stable storefront keys."""
    if "additional_details" not in product:
        return None
    raw = product.get("additional_details")
    if raw is None:
        return {}
    entries = raw.items() if isinstance(raw, dict) else raw if isinstance(raw, list) else []
    details = {}
    for item in entries:
        if isinstance(raw, dict):
            name, value = item
        elif isinstance(item, dict):
            name, value = item.get("name"), item.get("value")
        else:
            continue
        key = re.sub(r"[^a-z0-9]+", "_", str(name or "").strip().lower()).strip("_")
        value = clean_text(value)
        if key and value:
            details[key] = value
    return details

def sync(products: list[dict], catalog: dict) -> tuple[list[str], list[str], list[str], list[str]]:
    existing = catalog.setdefault("products", [])
    by_permalink = {
        str(p.get("permalink", "")).strip().lower(): p
        for p in existing if p.get("permalink")
    }
    by_alias = {
        str(alias).strip().lower(): p
        for p in existing
        for alias in (p.get("permalink_aliases") or [])
        if alias
    }
    by_url = {
        product_identity_url(p.get("url")): p
        for p in existing if product_identity_url(p.get("url"))
    }
    used_slugs = {str(p.get("landing_slug")) for p in existing if p.get("landing_slug")}
    added: list[str] = []
    tag_updates: list[str] = []
    price_updates: list[str] = []
    content_updates: list[str] = []

    for product in products:
        permalink = extract_permalink(product)
        incoming_url = product_identity_url(product_url(product, permalink)) if permalink else ""
        current = by_permalink.get(permalink.strip().lower()) if permalink else None
        if current is None and permalink:
            current = by_alias.get(permalink.strip().lower())
        incoming_id = str(product.get("id") or "")
        if current is None and incoming_id:
            current = next((p for p in existing if str(p.get("product_id") or "") == incoming_id), None)
        if current is None and incoming_url:
            current = by_url.get(incoming_url)

        # Gumroad is authoritative for source-owned product fields. Keep the
        # existing landing slug and all storefront-only editorial/localization data.
        if current is not None:
            changed = False
            current["published"] = product.get("published") is True
            if incoming_id and current.get("product_id") != incoming_id:
                current["product_id"] = incoming_id
                changed = True
            if permalink and current.get("permalink") != permalink:
                # Once a product is known, its storefront permalink is a stable
                # identity shared by landing-page HTML and locale JSON keys.
                # Gumroad may expose a custom checkout alias as its API permalink;
                # retain the existing identity and record the incoming value only
                # as an alias instead of breaking localization references.
                aliases = current.setdefault("permalink_aliases", [])
                if permalink not in aliases:
                    aliases.append(permalink)
                    changed = True
                by_alias[permalink.strip().lower()] = current
                if not current.get("permalink"):
                    current["permalink"] = permalink
                    changed = True
            incoming_name = clean_text(product.get("name"))
            if incoming_name and current.get("name") != incoming_name:
                current["name"] = incoming_name
                changed = True
            incoming_cover = extract_cover(product)
            if incoming_cover and current.get("cover_url") != incoming_cover:
                current["cover_url"] = incoming_cover
                changed = True
            incoming_summary = extract_summary(product)
            if incoming_summary and incoming_summary not in {".", "-", "—"} and current.get("summary") != incoming_summary:
                current["summary"] = incoming_summary
                changed = True
            incoming_description = extract_full_description(product)
            if len(clean_text(incoming_description)) >= 35 and clean_text(incoming_description) not in {".", "-", "—"} and current.get("full_description") != incoming_description:
                current["full_description"] = incoming_description
                changed = True
            incoming_product_url = product_url(product, permalink) if permalink else ""
            if incoming_product_url and current.get("url") != incoming_product_url:
                current["url"] = incoming_product_url
                changed = True
            try:
                incoming_price = price_in_usd(product)
            except ValueError as exc:
                print(f"::warning::Keeping last verified price for {current.get('name') or permalink}: {exc}")
            else:
                if round(float(current.get("price_usd", -1)), 2) != incoming_price:
                    current["price_usd"] = incoming_price
                    price_updates.append(str(current.get("name") or permalink))
            customizable = product.get("customizable_price", product.get("pay_what_you_want"))
            if customizable is not None:
                current["pay_what_you_want"] = bool(customizable)
            if product.get("currency"):
                current["currency"] = str(product["currency"]).lower()
            incoming_details = extract_product_details(product)
            if incoming_details is not None and current.get("product_details") != incoming_details:
                current["product_details"] = incoming_details
                changed = True
            incoming_tags = normalize_gumroad_tags(product.get("tags"))
            if incoming_tags and current.get("tags") != incoming_tags:
                current["tags"] = incoming_tags
                tag_updates.append(str(current.get("name") or permalink))
            if changed:
                content_updates.append(str(current.get("name") or permalink))
            continue

        # Never import or prepare a product that Gumroad currently marks unpublished.
        if product.get("published") is not True or not permalink:
            continue
        try:
            record = build_record(product, used_slugs)
        except ValueError as exc:
            print(f"::warning::Skipping {product.get('name', permalink)}: {exc}")
            continue
        existing.append(record)
        by_permalink[permalink.strip().lower()] = record
        for alias in record.get("permalink_aliases") or []:
            by_alias[str(alias).strip().lower()] = record
        record_url_identity = product_identity_url(record.get("url"))
        if record_url_identity:
            by_url[record_url_identity] = record
        used_slugs.add(record["landing_slug"])
        added.append(record["name"])

    catalog["product_count"] = len(existing)
    catalog["verified_at"] = dt.datetime.now(dt.timezone.utc).date().isoformat()
    return added, tag_updates, price_updates, content_updates

def main() -> int:
    token = os.environ.get("GUMROAD_ACCESS_TOKEN", "").strip()
    if not token:
        print("::warning::GUMROAD_ACCESS_TOKEN is not configured. Sync was skipped; add it in GitHub Actions repository secrets to enable automatic discovery.")
        return 0

    verify_connected_store(token)
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    gumroad_products = enrich_products_with_details(token, fetch_products(token))
    added, tag_updates, price_updates, content_updates = sync(gumroad_products, catalog)

    if added or tag_updates or price_updates or content_updates:
        CATALOG_PATH.write_text(
            json.dumps(catalog, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    print(f"Added {len(added)} newly published Gumroad product(s).")
    # Public-safe diagnostics help classify newly discovered products without
    # guessing from a permalink or exposing account credentials.
    for name in added:
        record = next((p for p in catalog["products"] if p.get("name") == name), {})
        print("NEW_PRODUCT_DIAGNOSTIC: " + json.dumps({
            "name": record.get("name"),
            "permalink": record.get("permalink"),
            "tags": record.get("tags", []),
            "summary": str(record.get("summary") or "")[:500],
            "full_description": str(record.get("full_description") or "")[:1200],
        }, ensure_ascii=False))
    print(f"Refreshed Gumroad tag metadata for {len(tag_updates)} existing product(s).")
    print(f"Updated source-owned product content and additional details for {len(content_updates)} existing product(s).")
    print(f"Updated verified USD prices for {len(price_updates)} existing product(s).")
    for name in price_updates:
        print(f" - price refreshed: {name}")
    if tag_updates:
        for name in tag_updates:
            print(f" - tags refreshed: {name}")
    print(f"Catalogue now contains {len(catalog['products'])} products.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"::error::{exc}")
        raise
