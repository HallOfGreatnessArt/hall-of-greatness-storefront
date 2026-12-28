#!/usr/bin/env python3
"""Strict indexability audit for every published product landing page."""
from __future__ import annotations

import json
import math
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://hallofgreatnessart.github.io/hall-of-greatness-storefront/"
EXPECTED_LANDING_PAGES = 92
SM_NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
IMAGE_NS = "http://www.google.com/schemas/sitemap-image/1.1"


class HeadParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = []
        self.meta = []
        self.title_parts = []
        self.in_title = False
        self.jsonld_parts = []
        self.in_jsonld = False
        self.current_jsonld = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag.lower() == "link":
            self.links.append(attrs)
        elif tag.lower() == "meta":
            self.meta.append(attrs)
        elif tag.lower() == "title":
            self.in_title = True
        elif tag.lower() == "script" and attrs.get("type", "").lower() == "application/ld+json":
            self.in_jsonld = True
            self.current_jsonld = []

    def handle_endtag(self, tag):
        if tag.lower() == "title":
            self.in_title = False
        elif tag.lower() == "script" and self.in_jsonld:
            self.jsonld_parts.append("".join(self.current_jsonld))
            self.in_jsonld = False
            self.current_jsonld = []

    def handle_data(self, data):
        if self.in_title:
            self.title_parts.append(data)
        if self.in_jsonld:
            self.current_jsonld.append(data)


def fail(message: str) -> None:
    raise SystemExit("LANDING INDEXABILITY FAILED: " + message)


def meta_values(parser: HeadParser, key: str, value: str) -> list[str]:
    return [
        item.get("content", "").strip()
        for item in parser.meta
        if item.get(key, "").lower() == value.lower()
    ]


def product_nodes(value):
    if isinstance(value, list):
        for item in value:
            yield from product_nodes(item)
    elif isinstance(value, dict):
        graph = value.get("@graph")
        if graph is not None:
            yield from product_nodes(graph)
        kind = value.get("@type", [])
        kinds = [kind] if isinstance(kind, str) else kind
        if "Product" in kinds:
            yield value


def same_resource(left: str, right: str) -> bool:
    a, b = urlparse(left), urlparse(right)
    return (a.scheme, a.netloc, a.path) == (b.scheme, b.netloc, b.path)


catalog = json.loads((ROOT / "catalog-data.json").read_text(encoding="utf-8"))
published = [
    product for product in catalog.get("products", [])
    if product.get("published") is True and product.get("landing_slug")
]
if len(published) != EXPECTED_LANDING_PAGES:
    fail(
        f"expected {EXPECTED_LANDING_PAGES} published landing pages for this audit, "
        f"found {len(published)}; review the target count before changing this guard"
    )

expected_urls = set()
expected_images = {}
titles_seen = {}
descriptions_seen = {}

for product in published:
    slug = str(product["landing_slug"]).strip("/")
    canonical = BASE + "landing/" + slug + "/"
    expected_urls.add(canonical)
    expected_images[canonical] = product["cover_url"].strip()
    page_path = ROOT / "landing" / slug / "index.html"
    if not page_path.is_file():
        fail(f"{slug}: landing HTML file is missing")

    parser = HeadParser()
    parser.feed(page_path.read_text(encoding="utf-8"))
    title = "".join(parser.title_parts).strip()
    if not title:
        fail(f"{slug}: missing document title")
    if title in titles_seen:
        fail(f"{slug}: duplicate title also used by {titles_seen[title]}")
    titles_seen[title] = slug

    descriptions = meta_values(parser, "name", "description")
    if len(descriptions) != 1 or not descriptions[0]:
        fail(f"{slug}: expected exactly one non-empty meta description")
    description = descriptions[0]
    if len(description) > 160:
        fail(f"{slug}: meta description exceeds 160 characters")
    if description in descriptions_seen:
        fail(f"{slug}: duplicate meta description also used by {descriptions_seen[description]}")
    descriptions_seen[description] = slug

    canonicals = [
        link.get("href", "").strip()
        for link in parser.links
        if "canonical" in link.get("rel", "").lower().split()
    ]
    if canonicals != [canonical]:
        fail(f"{slug}: expected exactly one self-referencing canonical {canonical}; found {canonicals}")

    robots = meta_values(parser, "name", "robots")
    googlebot = meta_values(parser, "name", "googlebot")
    for directive in robots + googlebot:
        if "noindex" in directive.lower():
            fail(f"{slug}: page contains a noindex directive")

    og_urls = meta_values(parser, "property", "og:url")
    if og_urls != [canonical]:
        fail(f"{slug}: og:url must match canonical; found {og_urls}")
    if len(meta_values(parser, "property", "og:title")) != 1:
        fail(f"{slug}: expected exactly one Open Graph title")
    if len(meta_values(parser, "property", "og:description")) != 1:
        fail(f"{slug}: expected exactly one Open Graph description")

    schemas = []
    for raw in parser.jsonld_parts:
        try:
            schemas.append(json.loads(raw))
        except json.JSONDecodeError as exc:
            fail(f"{slug}: invalid JSON-LD ({exc})")
    products_in_schema = [node for schema in schemas for node in product_nodes(schema)]
    if len(products_in_schema) != 1:
        fail(f"{slug}: expected exactly one Product JSON-LD object; found {len(products_in_schema)}")
    schema = products_in_schema[0]
    if schema.get("name") != product["name"]:
        fail(f"{slug}: Product JSON-LD name does not match catalogue")
    schema_images = schema.get("image", [])
    if isinstance(schema_images, str):
        schema_images = [schema_images]
    if product["cover_url"] not in schema_images:
        fail(f"{slug}: Product JSON-LD is missing the verified catalogue cover")
    offer = schema.get("offers", {})
    if isinstance(offer, list):
        offer = offer[0] if offer else {}
    if not same_resource(str(offer.get("url", "")), str(product["url"])):
        fail(f"{slug}: Product JSON-LD offer URL does not match the catalogue product URL")
    if str(offer.get("priceCurrency", "")).upper() != str(product.get("currency", "USD")).upper():
        fail(f"{slug}: Product JSON-LD currency does not match the catalogue")
    try:
        schema_price = float(offer.get("price"))
        catalogue_price = float(product["price_usd"])
    except (TypeError, ValueError, KeyError):
        fail(f"{slug}: Product JSON-LD or catalogue price is missing/invalid")
    if not math.isclose(schema_price, catalogue_price, rel_tol=0, abs_tol=0.000001):
        fail(f"{slug}: Product JSON-LD price does not match the catalogue")

sitemap_path = ROOT / "sitemap.xml"
sitemap_root = ET.parse(sitemap_path).getroot()
if sitemap_root.tag != f"{{{SM_NS}}}urlset":
    fail("sitemap.xml has an unexpected root element")
url_nodes = sitemap_root.findall(f"{{{SM_NS}}}url")
locs = [node.findtext(f"{{{SM_NS}}}loc", default="") for node in url_nodes]
if len(locs) != len(set(locs)):
    fail("sitemap.xml contains duplicate URLs")
landing_locs = {loc for loc in locs if "/landing/" in loc}
if landing_locs != expected_urls or len(landing_locs) != EXPECTED_LANDING_PAGES:
    fail(
        f"sitemap must contain each of the {EXPECTED_LANDING_PAGES} exact landing URLs once; "
        f"found {len(landing_locs)}"
    )
for node in url_nodes:
    loc = node.findtext(f"{{{SM_NS}}}loc", default="")
    if loc not in expected_images:
        continue
    images = node.findall(f"{{{IMAGE_NS}}}image")
    if len(images) != 1:
        fail(f"{loc}: expected exactly one image sitemap entry")
    image_loc = images[0].findtext(f"{{{IMAGE_NS}}}loc", default="")
    if image_loc != expected_images[loc]:
        fail(f"{loc}: sitemap image URL does not match the verified catalogue cover")

robots_path = ROOT / "robots.txt"
robots = robots_path.read_text(encoding="utf-8")
if "User-agent: *" not in robots or "Allow: /" not in robots:
    fail("robots.txt must allow crawling")
if "Sitemap: " + BASE + "sitemap.xml" not in robots:
    fail("robots.txt does not point to the production sitemap")

print(
    f"LANDING INDEXABILITY OK: {len(published)} product pages; "
    "self-canonicals, indexability directives, unique metadata, Product JSON-LD, "
    "sitemap URLs/images, and robots.txt verified."
)
