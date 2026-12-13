#!/usr/bin/env python3
"""Classify published Gumroad catalogue products into the three storefront sections.

Gumroad API tags are authoritative when they identify a section. The exact-
permalink manifest is a compatibility fallback for the already-published
catalogue and for legacy products whose public feed omits tags.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG_PATH = ROOT / "catalog-data.json"
CLASSIFICATIONS_PATH = ROOT / "product-classifications.json"

TAG_TYPES = {
    "art-decor": "art-decor",
    "lifestyle": "lifestyle",
    "art": "art-decor",
    "decor": "art-decor",
    "decoration": "art-decor",
    "wall-art": "art-decor",
    "printable-art": "art-decor",
    "wallpaper": "art-decor",
    "wallpapers": "art-decor",
    "phone-wallpapers": "art-decor",
    "luxury-wallpaper": "art-decor",
    "ebooks": "ebook",
    "ebook": "ebook",
    "e-book": "ebook",
    "digital-ebook": "ebook",
    "digital-book": "ebook",
    "courses": "course",
    "course": "course",
    "online-course": "course",
    "educational-course": "course",
    "training": "course",
    "ai-course": "course",
    "كورسات": "course",
}
CANONICAL_TAG = {"art-decor": "art-decor", "ebook": "ebooks", "course": "courses", "lifestyle": "lifestyle"}
VALID_TYPES = set(CANONICAL_TAG)


def normalize_tags(value: object) -> list[str]:
    if not isinstance(value, list):
        raise ValueError("Product tags must be a list")
    result = []
    for item in value:
        if isinstance(item, dict):
            item = item.get("name")
        if isinstance(item, str) and item.strip():
            tag = item.strip().lower().replace("_", "-").replace(" ", "-")
            if tag not in result:
                result.append(tag)
    return result


def type_from_tags(tags: list[str]) -> str | None:
    found = {TAG_TYPES[tag] for tag in tags if tag in TAG_TYPES}
    # "ai-course" is descriptive, not an authoritative section tag. Keep an
    # EPUB carrying both "ai-course" and "ebooks" in E-Books; a standalone
    # "ai-course" tag identifies a course.
    explicit_course_tags = {"courses", "course", "online-course", "educational-course", "training"}
    ebook_tags = {"ebooks", "ebook", "e-book", "digital-ebook", "digital-book"}
    if "ai-course" in tags and not (set(tags) & explicit_course_tags) and (set(tags) & ebook_tags):
        found.discard("course")
    if len(found) > 1:
        raise ValueError("Conflicting section tags: " + ", ".join(sorted(found)))
    return next(iter(found), None)


def apply_classifications(catalog: dict, manifest: dict) -> int:
    products = catalog.get("products")
    classifications = manifest.get("products")
    if not isinstance(products, list) or not isinstance(classifications, dict):
        raise ValueError("Catalogue products and classification manifest products must be valid objects")

    by_permalink = {}
    for product in products:
        if not isinstance(product, dict):
            continue
        permalink = str(product.get("permalink", "")).strip()
        if permalink:
            by_permalink[permalink] = product
        for alias in product.get("permalink_aliases", []):
            alias = str(alias).strip()
            if alias:
                by_permalink.setdefault(alias, product)
    # Historical manifest entries may refer to a previous Gumroad permalink.
    # They remain valid only when sync_gumroad_catalog preserved that alias on
    # the same product record. Truly unknown manifest entries still fail closed.
    missing = sorted(set(classifications) - set(by_permalink))
    if missing:
        raise ValueError("Classification manifest references unknown catalogue permalinks: " + ", ".join(missing))

    applied = 0
    for product in products:
        if not isinstance(product, dict) or product.get("published") is not True or product.get("archived") is True:
            continue
        permalink = str(product.get("permalink", "")).strip()
        tags = normalize_tags(product.get("tags", []))
        fallback = classifications.get(permalink)
        if fallback is None:
            # A source permalink can change while the curated classification
            # manifest still references the previous permalink. Resolve that
            # entry through the alias preserved by the Gumroad sync.
            for alias in product.get("permalink_aliases", []):
                alias = str(alias).strip()
                if alias in classifications:
                    fallback = classifications[alias]
                    break
        override = bool(fallback and fallback.get("override") is True)
        if override:
            # Explicit product-level placement wins over legacy section tags;
            # descriptive tags are retained, only conflicting section tags removed.
            tags = [tag for tag in tags if tag not in TAG_TYPES]
        tagged_type = type_from_tags(tags)
        fallback_type = None
        fallback_tags = []
        if fallback is not None:
            if not isinstance(fallback, dict):
                raise ValueError(f"Invalid classification for {permalink}")
            fallback_type = str(fallback.get("content_type", "")).strip().lower()
            if fallback_type not in VALID_TYPES:
                raise ValueError(f"Invalid content_type for {permalink}: {fallback_type}")
            fallback_tags = normalize_tags(fallback.get("tags", []))
            if fallback_tags and type_from_tags(fallback_tags) != fallback_type:
                raise ValueError(f"Manifest tags do not match content_type for {permalink}")

        # Gumroad's descriptive SEO tags often omit the storefront section tag.
        # Preserve a previously verified catalogue classification when neither
        # source tags nor the curated permalink manifest supplies a replacement.
        stored_type = str(product.get("content_type", "")).strip().lower()
        if stored_type and stored_type not in VALID_TYPES:
            raise ValueError(f"Invalid stored content_type for {permalink}: {stored_type}")
        fallback_type = fallback_type or stored_type or None

        # Real Gumroad tags take precedence over the legacy curated fallback.
        content_type = fallback_type if override else (tagged_type or fallback_type)
        if content_type is None:
            product.pop("content_type", None)
            continue

        canonical = CANONICAL_TAG[content_type]
        if canonical not in tags:
            tags.append(canonical)
        product["tags"] = tags
        product["content_type"] = content_type
        applied += 1
    return applied


def main() -> int:
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    manifest = json.loads(CLASSIFICATIONS_PATH.read_text(encoding="utf-8"))
    applied = apply_classifications(catalog, manifest)
    CATALOG_PATH.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    counts = {kind: sum(p.get("published") is True and p.get("content_type") == kind for p in catalog["products"])
              for kind in sorted(VALID_TYPES)}
    print(f"Classified {applied} published product(s): " + ", ".join(f"{k}={v}" for k, v in counts.items()))
    unclassified = [p.get("permalink") for p in catalog["products"] if p.get("published") is True and p.get("content_type") not in VALID_TYPES]
    print("Unclassified published products (not displayed in a section): " + (", ".join(map(str, unclassified)) or "none"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
