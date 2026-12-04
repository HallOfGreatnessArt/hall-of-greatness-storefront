#!/usr/bin/env python3
"""Read published Gumroad products and synchronize the storefront catalogue.

This script is read-only against Gumroad. It appends new published products and
refreshes verified USD prices and section tags in the local catalogue for known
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
from urllib.parse import urljoin, urlparse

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


def extract_summary(product: dict) -> str:
    summary = clean_text(product.get("summary"))
    if summary:
        return summary
    description = str(product.get("description") or "")
    blocks = [clean_text(part) for part in re.split(r"(?:\r?\n){2,}|</p>|<br\s*/?>", description, flags=re.I)]
    blocks = [part for part in blocks if len(part) >= 35]
    if blocks:
        return blocks[0][:420]
    return ""


def extract_cover(product: dict) -> str:
    """Return an actual image URL; never use a video cover in an img element."""
    for cover in product.get("covers") or []:
        if isinstance(cover, dict) and str(cover.get("type", "")).lower() != "video":
            value = cover.get("url")
            if isinstance(value, str) and value.startswith("https://"):
                return value
    for key in ("thumbnail_url", "cover_url", "preview_url"):
        value = product.get(key)
        if isinstance(value, str) and value.startswith("https://"):
            return value
    return ""


def extract_permalink(product: dict) -> str:
    # Prefer Gumroad's public product URL; custom_permalink is only a fallback.
    for key in ("short_url", "url"):
        value = product.get(key)
        if isinstance(value, str):
            path = urlparse(value).path.rstrip("/")
            if "/l/" in path:
                return path.split("/l/", 1)[1]
    value = product.get("permalink") or product.get("custom_permalink")
    return str(value).strip().strip("/") if value else ""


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


def normalize_product_details(value: object) -> dict:
    """Convert Gumroad additional_details arrays into the storefront's keyed schema."""
    if isinstance(value, dict):
        return {str(k): str(v) for k, v in value.items() if v is not None and str(v).strip()}
    if isinstance(value, list):
        result = {}
        for item in value:
            if isinstance(item, dict):
                key = str(item.get("name", "")).strip()
                val = str(item.get("value", "")).strip()
                if key and val:
                    result[re.sub(r"[^a-z0-9]+", "_", key.lower()).strip("_")] = val
        return result
    return {}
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
    }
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

def sync(products: list[dict], catalog: dict) -> tuple[list[str], list[str], list[str]]:
    """Synchronize canonical commercial content from Gumroad without touching locale files."""
    existing = catalog.setdefault("products", [])
    by_permalink = {str(p.get("permalink", "")).strip().lower(): p for p in existing if p.get("permalink")}
    by_url = {product_identity_url(p.get("url")): p for p in existing if product_identity_url(p.get("url"))}
    by_name = {clean_text(p.get("name")).casefold(): p for p in existing if p.get("name")}
    incoming_by_name = {clean_text(p.get("name")).casefold(): extract_permalink(p) for p in products if p.get("name") and extract_permalink(p)}
    used_slugs = {str(p.get("landing_slug")) for p in existing if p.get("landing_slug")}
    added, tag_updates, price_updates = [], [], []

    for product in products:
        permalink = extract_permalink(product)
        if not permalink:
            continue
        incoming_url = product_identity_url(product_url(product, permalink))
        current = by_permalink.get(permalink.casefold()) or by_url.get(incoming_url)
        if product.get("published") is not True:
            if current is not None:
                current["published"] = False
            continue

        if current is None:
            product_for_record = dict(product)
            if product.get("is_bundle"):
                raw_members = product.get("bundle_contents") or product.get("bundle_products") or []
                resolved_members = []
                for member in raw_members:
                    member_name = member.get("name", "") if isinstance(member, dict) else str(member)
                    member_permalink = member.get("permalink", "") if isinstance(member, dict) else ""
                    if not member_permalink and member_name:
                        member_permalink = incoming_by_name.get(clean_text(member_name).casefold(), "")
                    if member_permalink:
                        resolved_members.append(member_permalink)
                product_for_record["bundle_contents"] = resolved_members
            try:
                record = build_record(product_for_record, used_slugs)
            except ValueError as exc:
                print(f"::warning::Skipping {product.get('name', permalink)}: {exc}")
                continue
            if isinstance(product.get("description"), str):
                record["full_description"] = product["description"]
            if isinstance(product.get("additional_details"), list):
                record["product_details"] = normalize_product_details(product["additional_details"])
            existing.append(record)
            by_permalink[permalink.casefold()] = record
            by_name[clean_text(record.get("name")).casefold()] = record
            used_slugs.add(record["landing_slug"])
            added.append(record["name"])
            current = record
            continue

        changed = False
        current["published"] = True
        canonical_name = clean_text(product.get("name"))
        if canonical_name and current.get("name") != canonical_name:
            current["name"] = canonical_name
            changed = True
        try:
            price = price_in_usd(product)
        except ValueError as exc:
            print(f"::warning::Keeping last verified price for {current.get('name')}: {exc}")
        else:
            if round(float(current.get("price_usd", -1)), 2) != price:
                current["price_usd"] = price
                price_updates.append(canonical_name or permalink)
                changed = True
        canonical_url = product_url(product, permalink)
        if current.get("url") != canonical_url:
            current["url"] = canonical_url
            changed = True
        current["permalink"] = permalink
        if product.get("currency"):
            current["currency"] = str(product["currency"]).lower()
        pw = product.get("customizable_price", product.get("pay_what_you_want"))
        if pw is not None:
            current["pay_what_you_want"] = bool(pw)

        summary = extract_summary(product)
        if summary and current.get("summary") != summary:
            current["summary"] = summary
            changed = True
        description = product.get("description")
        if isinstance(description, str) and description.strip() and current.get("full_description") != description:
            current["full_description"] = description
            changed = True
        details = product.get("additional_details")
        if isinstance(details, list) and details and current.get("product_details") != normalize_product_details(details):
            current["product_details"] = normalize_product_details(details)
            changed = True

        # A video cover is never used as an image. Prefer a real image cover or thumbnail.
        cover = ""
        for item in product.get("covers") or []:
            if isinstance(item, dict) and item.get("type") != "video":
                candidate = item.get("url")
                if isinstance(candidate, str) and candidate.startswith("https://"):
                    cover = candidate
                    break
        if not cover:
            for key in ("thumbnail_url", "cover_url", "preview_url"):
                candidate = product.get(key)
                if isinstance(candidate, str) and candidate.startswith("https://"):
                    cover = candidate
                    break
        if cover and current.get("cover_url") != cover:
            current["cover_url"] = cover
            changed = True

        tags = normalize_gumroad_tags(product.get("tags"))
        if tags and current.get("tags") != tags:
            current["tags"] = tags
            tag_updates.append(canonical_name or permalink)
            changed = True
        category = product.get("category")
        if isinstance(category, dict) and category.get("path"):
            if current.get("gumroad_category") != category["path"]:
                current["gumroad_category"] = category["path"]
                changed = True

        current["is_bundle"] = bool(product.get("is_bundle", False))
        if current["is_bundle"]:
            raw_items = product.get("bundle_contents") or product.get("bundle_products") or []
            resolved = []
            for item in raw_items:
                item_name = item.get("name", "") if isinstance(item, dict) else str(item)
                item_permalink = item.get("permalink", "") if isinstance(item, dict) else ""
                match = by_permalink.get(str(item_permalink).casefold()) if item_permalink else None
                if match is None and item_name:
                    normalized_name = clean_text(item_name).casefold()
                    match = by_name.get(normalized_name)
                    if match is None and incoming_by_name.get(normalized_name):
                        resolved.append(incoming_by_name[normalized_name])
                        continue
                if match and match.get("permalink"):
                    resolved.append(match["permalink"])
            if resolved and current.get("bundle_contents") != resolved:
                current["bundle_contents"] = resolved
                changed = True
        if changed:
            print(f"Updated canonical Gumroad content: {canonical_name or permalink}")

    # The storefront catalogue intentionally contains published products only.
    existing[:] = [item for item in existing if item.get("published") is True]
    catalog["product_count"] = len(existing)
    catalog["verified_at"] = dt.datetime.now(dt.timezone.utc).date().isoformat()
    return added, tag_updates, price_updates

def main() -> int:
    token = os.environ.get("GUMROAD_ACCESS_TOKEN", "").strip()
    if not token:
        print("::warning::GUMROAD_ACCESS_TOKEN is not configured. Sync was skipped; add it in GitHub Actions repository secrets to enable automatic discovery.")
        return 0

    verify_connected_store(token)
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    gumroad_products = fetch_products(token)
    before = json.dumps(catalog, ensure_ascii=False, sort_keys=True)
    added, tag_updates, price_updates = sync(gumroad_products, catalog)
    after = json.dumps(catalog, ensure_ascii=False, sort_keys=True)

    if after != before:
        CATALOG_PATH.write_text(
            json.dumps(catalog, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    print(f"Added {len(added)} newly published Gumroad product(s).")
    print(f"Refreshed Gumroad tag metadata for {len(tag_updates)} existing product(s).")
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
