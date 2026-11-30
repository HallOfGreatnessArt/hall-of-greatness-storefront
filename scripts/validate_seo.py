#!/usr/bin/env python3
"""Validate homepage/landing HTML SEO structure and the generated XML sitemap."""
import json
from html.parser import HTMLParser
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://hallofgreatnessart.github.io/hall-of-greatness-storefront/"
catalog = json.loads((ROOT / "catalog-data.json").read_text(encoding="utf-8"))
published = [p for p in catalog["products"] if p.get("published") and p.get("landing_slug")]

class SEOParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.meta = []
        self.title_depth = 0
        self.title_text = []
    def handle_starttag(self, tag, attrs):
        if tag.lower() == "meta":
            self.meta.append(dict(attrs))
        elif tag.lower() == "title":
            self.title_depth += 1
    def handle_endtag(self, tag):
        if tag.lower() == "title" and self.title_depth:
            self.title_depth -= 1
    def handle_data(self, data):
        if self.title_depth:
            self.title_text.append(data)

def validate_html(path, expected_canonical, homepage=False):
    source = path.read_text(encoding="utf-8")
    assert source.lower().count("<head>") == 1, f"{path}: expected one opening head tag"
    assert source.lower().count("</head>") == 1, f"{path}: expected one closing head tag"
    parser = SEOParser()
    parser.feed(source)
    assert parser.title_text and "".join(parser.title_text).strip(), f"{path}: missing title"
    meta = parser.meta
    assert any(m.get("name", "").lower() == "description" and m.get("content", "").strip() for m in meta), f"{path}: missing meta description"
    assert any(m.get("name", "").lower() == "robots" and "noindex" in m.get("content", "").lower() for m in meta) is False, f"{path}: unexpected noindex"
    assert f'<link rel="canonical" href="{expected_canonical}">' in source, f"{path}: canonical mismatch"
    if homepage:
        for marker in ('property="og:title"', 'property="og:description"', 'name="twitter:card"'):
            assert marker in source, f"{path}: missing {marker}"
        assert 'name="google-site-verification"' in source, f"{path}: verification meta missing"
    else:
        assert 'property="og:title"' in source and 'property="og:description"' in source, f"{path}: missing Open Graph metadata"
    return source

home_path = ROOT / "index.html"
validate_html(home_path, BASE, homepage=True)
home_source = home_path.read_text(encoding="utf-8")
assert 'href="./products/"' in home_source, "Homepage is missing the product directory link"
directory_path = ROOT / "products" / "index.html"
directory_source = validate_html(directory_path, BASE + "products/")
directory_links = [p for p in published if f'href="../landing/{p["landing_slug"].strip("/")}/"' in directory_source]
assert len(directory_links) == len(published), f"Product directory must link all {len(published)} published landing pages; found {len(directory_links)}"
assert directory_source.count('href="../landing/') == len(published), "Product directory contains duplicate or unexpected landing links"

for product in published:
    slug = product["landing_slug"].strip("/")
    path = ROOT / "landing" / slug / "index.html"
    assert path.is_file(), f"Missing landing page: {path}"
    validate_html(path, BASE + "landing/" + slug + "/")

robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
assert "User-agent: *" in robots and "Allow: /" in robots
assert "Sitemap: " + BASE + "sitemap.xml" in robots

sitemap_path = ROOT / "sitemap.xml"
root = ET.parse(sitemap_path).getroot()
sm = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9",
      "image": "http://www.google.com/schemas/sitemap-image/1.1"}
assert root.tag == "{http://www.sitemaps.org/schemas/sitemap/0.9}urlset"
locs = [node.text for node in root.findall("sm:url/sm:loc", sm)]
expected = {BASE, BASE + "privacy.html", BASE + "terms.html", BASE + "contact.html", BASE + "products/"}
expected.update(BASE + "landing/" + p["landing_slug"].strip("/") + "/" for p in published)
publishing_pages = [
    "publishing/", "publishing/books/",
    "publishing/books/the-ai-power-game/",
    "publishing/books/the-ai-black-box/",
    "publishing/books/the-humanity-test/",
    "publishing/books/the-algorithm-empire/",
    "publishing/about/", "publishing/rights/",
]
expected.update(BASE + relative for relative in publishing_pages)
for relative in publishing_pages:
    page_path = ROOT / relative / "index.html"
    assert page_path.is_file(), f"Missing Publishing page: {page_path}"
    source = page_path.read_text(encoding="utf-8")
    assert "<title>" in source and "</title>" in source, f"Missing Publishing page title: {page_path}"
    assert 'name="description"' in source, f"Missing Publishing meta description: {page_path}"
    assert "noindex" not in source.lower(), f"Unexpected noindex on Publishing page: {page_path}"
assert len(locs) == len(set(locs)), "Duplicate sitemap URLs"
assert set(locs) == expected, f"Sitemap mismatch: expected {len(expected)} URLs, got {len(locs)}"
image_entries = root.findall("sm:url/image:image", sm)
assert len(image_entries) == len(published), f"Expected {len(published)} image entries, got {len(image_entries)}"

# Regression coverage for the issues found in the 2026-11-30 JavaScript-rendered audit.
audited_product_slugs = [
    "a-shelter-of-love", "a-stairway-of-hands", "aurelle", "golden-flow",
    "last-cry-of-earth", "roots-of-tenderness", "serenity", "silent-horizons",
    "the-art-of-stillness", "the-coptic-soul-of-egypt", "the-golden-gaze",
    "the-golden-veil-of-serenity", "the-humanity-legacy",
    "the-light-we-leave-each-other", "the-queen-of-the-nile",
    "the-tree-that-refused-to-die", "the-ai-black-box",
    "the-humanity-test", "the-algorithm-empire",
    "the-ai-power-game-understand-adapt-thrive",
]
audit_descriptions = []
for slug in audited_product_slugs:
    page = ROOT / "landing" / slug / "index.html"
    parser = SEOParser()
    parser.feed(page.read_text(encoding="utf-8"))
    descriptions = [m.get("content", "").strip() for m in parser.meta
                    if m.get("name", "").lower() == "description"]
    assert len(descriptions) == 1, f"{page}: expected exactly one meta description"
    description = descriptions[0]
    assert 70 <= len(description) <= 160, f"{page}: meta description length {len(description)} outside 70-160"
    audit_descriptions.append(description)
assert len(audit_descriptions) == len(set(audit_descriptions)), "Duplicate descriptions remain in audited product pages"

# The two broken internal links must point to the actual catalog landing slugs.
heritage = (ROOT / "landing/egyptian-coptic-heritage/index.html").read_text(encoding="utf-8")
legacy = (ROOT / "landing/the-humanity-legacy/index.html").read_text(encoding="utf-8")
assert "../eternal-egypt-the-timeless-spirit-of-an-ancient-civilization/" in heritage
assert "../eternal-egypt/" not in heritage
assert "../a-bond-beyond-words-the-beauty-of-unconditional-love/" in legacy
assert "../a-bond-beyond-words/" not in legacy
assert (ROOT / "landing/eternal-egypt-the-timeless-spirit-of-an-ancient-civilization/index.html").is_file()
assert (ROOT / "landing/a-bond-beyond-words-the-beauty-of-unconditional-love/index.html").is_file()

# Keep page titles concise and heading hierarchy explicit on audited publishing pages.
for relative, maximum in [
    ("landing/the-ai-power-game-understand-adapt-thrive/index.html", 60),
    ("publishing/index.html", 60),
    ("publishing/rights/index.html", 60),
]:
    source = (ROOT / relative).read_text(encoding="utf-8")
    parser = SEOParser()
    parser.feed(source)
    title = "".join(parser.title_text).strip()
    assert len(title) <= maximum, f"{relative}: title too long ({len(title)})"
books_page = (ROOT / "publishing/books/index.html").read_text(encoding="utf-8")
assert '<h2 class="section-title">Explore the books</h2>' in books_page

print(f"SEO validation passed: homepage + {len(published)} landing pages.")
print(f"robots.txt passed; sitemap XML valid with {len(locs)} URLs and {len(image_entries)} image entries.")
