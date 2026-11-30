#!/usr/bin/env python3
"""Verify the deployed sitemap and robots.txt are fetchable by crawler-like clients."""
import json
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET
from pathlib import Path

BASE = "https://hallofgreatnessart.github.io/hall-of-greatness-storefront/"
SITEMAP_URL = BASE + "sitemap.xml"
ROBOTS_URL = BASE + "robots.txt"
GOOGLEBOT_UA = (
    "Mozilla/5.0 (compatible; Googlebot/2.1; "
    "+http://www.google.com/bot.html)"
)
NAMESPACES = {
    "sm": "http://www.sitemaps.org/schemas/sitemap/0.9",
    "image": "http://www.google.com/schemas/sitemap-image/1.1",
}


def fetch(url):
    request = Request(
        url,
        headers={
            "User-Agent": GOOGLEBOT_UA,
            "Accept": "application/xml,text/xml,text/plain,*/*;q=0.8",
            "Cache-Control": "no-cache",
        },
    )
    try:
        with urlopen(request, timeout=45) as response:
            body = response.read()
            final_url = response.geturl()
            content_type = response.headers.get_content_type().lower()
            if response.status != 200:
                raise AssertionError(f"{url}: expected HTTP 200, got {response.status}")
            if final_url.rstrip("/") != url.rstrip("/"):
                raise AssertionError(f"{url}: unexpected redirect destination {final_url}")
            return body, content_type
    except HTTPError as exc:
        raise AssertionError(f"{url}: HTTP {exc.code} {exc.reason}") from exc
    except URLError as exc:
        raise AssertionError(f"{url}: fetch failed: {exc.reason}") from exc


def main():
    sitemap_bytes, sitemap_type = fetch(SITEMAP_URL)
    if sitemap_type not in {"application/xml", "text/xml"}:
        raise AssertionError(
            f"Sitemap served with unexpected Content-Type {sitemap_type!r}; "
            "expected application/xml or text/xml"
        )
    if not sitemap_bytes.lstrip().startswith(b"<?xml"):
        raise AssertionError("Sitemap response does not begin with an XML declaration")
    try:
        root = ET.fromstring(sitemap_bytes)
    except ET.ParseError as exc:
        raise AssertionError(f"Published sitemap is not well-formed XML: {exc}") from exc

    expected_root = "{http://www.sitemaps.org/schemas/sitemap/0.9}urlset"
    if root.tag != expected_root:
        raise AssertionError(f"Unexpected sitemap root element: {root.tag}")

    locations = [
        (node.text or "").strip()
        for node in root.findall("sm:url/sm:loc", NAMESPACES)
    ]
    if not locations:
        raise AssertionError("Published sitemap contains zero <loc> entries")
    if len(locations) != len(set(locations)):
        raise AssertionError("Published sitemap contains duplicate URLs")

    base_parts = urlparse(BASE)
    for location in locations:
        parsed = urlparse(location)
        if parsed.scheme != "https" or parsed.netloc != base_parts.netloc:
            raise AssertionError(f"Non-canonical or off-site sitemap URL: {location}")
        if not parsed.path.startswith(base_parts.path):
            raise AssertionError(f"URL falls outside the GitHub Pages project path: {location}")

    catalog = json.loads(Path("catalog-data.json").read_text(encoding="utf-8"))
    published = [
        item for item in catalog["products"]
        if item.get("published") and item.get("landing_slug")
    ]
    expected_product_urls = {
        BASE + "landing/" + item["landing_slug"].strip("/") + "/"
        for item in published
    }
    missing_products = sorted(expected_product_urls - set(locations))
    if missing_products:
        raise AssertionError(
            f"{len(missing_products)} published product landing pages are missing "
            f"from sitemap; first missing: {missing_products[0]}"
        )

    robots_bytes, robots_type = fetch(ROBOTS_URL)
    if robots_type != "text/plain":
        raise AssertionError(
            f"robots.txt served with unexpected Content-Type {robots_type!r}"
        )
    robots = robots_bytes.decode("utf-8-sig")
    if "User-agent: *" not in robots or "Allow: /" not in robots:
        raise AssertionError("robots.txt must explicitly allow crawling for all agents")
    sitemap_directives = [
        line.split(":", 1)[1].strip()
        for line in robots.splitlines()
        if line.lower().startswith("sitemap:")
    ]
    if sitemap_directives != [SITEMAP_URL]:
        raise AssertionError(
            f"robots.txt must contain exactly the canonical sitemap URL; got {sitemap_directives}"
        )

    print(
        "PASS Googlebot-UA live sitemap fetch: "
        f"HTTP 200, {sitemap_type}, valid XML, {len(locations)} unique URLs, "
        f"{len(expected_product_urls)} published product URLs present."
    )
    print(
        "PASS Googlebot-UA live robots.txt fetch: "
        f"HTTP 200, {robots_type}, crawl allowed, canonical sitemap declared."
    )


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"::error::{exc}", file=sys.stderr)
        raise
