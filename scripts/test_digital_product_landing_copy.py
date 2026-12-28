#!/usr/bin/env python3
"""Regression checks for digital ebook/course landing-page copy.

Checks published product metadata against the current static landing pages and
guards against artwork-only copy leaking into books or courses.
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://hallofgreatnessart.github.io/hall-of-greatness-storefront/landing/"
catalog = json.loads((ROOT / "catalog-data.json").read_text(encoding="utf-8"))
products = [
    p for p in catalog["products"]
    if p.get("published") and p.get("content_type") in {"ebook", "course"}
]
assert len(products) == 9, f"Expected nine published digital books/courses, found {len(products)}"

ART_ONLY = (
    "The meaning behind the artwork",
    "More than decoration. A feeling that stays.",
    "Art that finds its place",
    "No physical artwork or frame will be shipped.",
    "Digital artwork · Instant download through Gumroad",
)
BUNDLE_NOTE = (
    "This is a digital book bundle. No physical books will be shipped. "
    "After purchase, access the five books and their included digital materials "
    "through your Gumroad library. Each title remains a separate product within the collection."
)
EBOOK_NOTE = (
    "This is a digital ebook. No physical book will be shipped. After purchase, "
    "Gumroad provides access to the digital files included with this product. "
    "Please review the included file details and usage terms before purchase."
)
COURSE_NOTE = (
    "This is a digital course. No physical item will be shipped. After purchase, "
    "Gumroad provides access to the course materials included with this product. "
    "Please review the course details before purchase."
)

for product in products:
    slug = product["landing_slug"]
    path = ROOT / "landing" / slug / "index.html"
    assert path.is_file(), f"{product['name']}: missing landing page {path}"
    page = path.read_text(encoding="utf-8")
    name = product["name"]
    expected_url = product["url"]
    expected_price = f'{float(product["price_usd"]):.2f}'
    title_match = re.search(r"<title>(.*?)</title>", page, re.S)
    assert title_match and html.unescape(title_match.group(1)) in {name, f"{name} | HALL OF GREATNESS"}, f"{name}: title mismatch"
    assert f'href="{BASE}{slug}/"' in page, f"{name}: canonical URL mismatch"
    assert f'href="{expected_url}"' in page, f"{name}: Gumroad checkout link mismatch"
    assert f'content="{expected_price}">' in page, f"{name}: price metadata mismatch"
    assert 'data-hog-full-description' in page, f"{name}: full description section missing"
    assert "Complete product overview" in page, f"{name}: digital product story label missing"
    assert "../../assets/utm-attribution.js" in page, f"{name}: campaign attribution script missing"
    assert "Complete artwork story" not in page, f"{name}: artwork-only story label remains"
    assert "No physical artwork or frame will be shipped." not in page, f"{name}: wrong physical-art disclaimer"
    assert "The meaning behind the artwork" not in page, f"{name}: artwork-only intro remains"
    assert "Art that finds its place" not in page, f"{name}: artwork-only placement remains"
    assert "Digital artwork · Instant download through Gumroad" not in page, f"{name}: artwork-only footer remains"
    if product.get("content_type") == "course":
        assert COURSE_NOTE in page, f"{name}: course delivery notice mismatch"
        assert "Explore the Course" in page, f"{name}: course CTA missing"
        assert "Course access" in page, f"{name}: course access section missing"
    elif product.get("is_bundle"):
        assert BUNDLE_NOTE in page, f"{name}: five-book bundle notice mismatch"
        assert "five books" in page.lower(), f"{name}: bundle contents context missing"
    elif product.get("permalink") == "AIMASTERYACADEMYCourse01":
        assert "Your digital edition" in page, f"{name}: digital edition section missing"
        assert "No physical book will be shipped." in page, f"{name}: ebook physical-delivery note missing"
    else:
        assert EBOOK_NOTE in page, f"{name}: ebook delivery notice mismatch"
        assert "No physical book will be shipped." in page, f"{name}: ebook physical-delivery note missing"

# The shared navigation label must no longer imply that every product is artwork.
i18n = (ROOT / "assets" / "landing-i18n.js").read_text(encoding="utf-8")
assert 'story:"Product Story"' in i18n, "English navigation still says Artwork Story"
assert 'story:"نظرة على المنتج"' in i18n, "Arabic navigation still says artwork story"

# Guard the generator so future pages use the same product-aware presentation.
generator = (ROOT / "scripts" / "generate_landing_pages.py").read_text(encoding="utf-8")
for marker in (
    'is_ebook = content_type == "ebook"',
    'is_course = content_type == "course"',
    'story_heading = "Course overview"',
    'story_heading = "Book overview"',
    'footer_label = "Digital course · Access through Gumroad"',
    'footer_label = "Digital ebook · Instant download through Gumroad"',
    'image_alt = f"{title} digital book cover"',
    '<script src="../../assets/utm-attribution.js" defer></script>',
):
    assert marker in generator, f"Generator missing product-type rule: {marker}"

print(f"DIGITAL PRODUCT LANDING QA: {len(products)}/{len(products)} ebook/course pages passed copy, metadata, canonical, checkout, and delivery checks.")
