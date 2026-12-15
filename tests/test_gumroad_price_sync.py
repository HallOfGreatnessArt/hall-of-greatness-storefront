#!/usr/bin/env python3
"""Regression tests for safe Gumroad price synchronization."""
import sys
import unittest
from unittest.mock import patch
from pathlib import Path

# Running this file directly sets sys.path to tests/, not the repository root.
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.sync_gumroad_catalog import fetch_products, sync


class GumroadPriceSyncTests(unittest.TestCase):
    def test_fetch_products_follows_every_next_page_url(self):
        import json
        class Response:
            def __init__(self, payload): self.payload = payload
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self): return json.dumps(self.payload).encode("utf-8")
        responses = [
            Response({"success": True, "products": [{"permalink": "first"}], "next_page_url": "/v2/products?page=2"}),
            Response({"success": True, "products": [{"permalink": "second"}], "next_page_url": "https://api.gumroad.com/v2/products?page=3"}),
            Response({"success": True, "products": [{"permalink": "third"}]}),
        ]
        requested = []
        def fake_urlopen(request, timeout):
            requested.append(request.full_url)
            return responses.pop(0)
        with patch("scripts.sync_gumroad_catalog.urllib.request.urlopen", side_effect=fake_urlopen):
            products = fetch_products("test-token")
        self.assertEqual([p["permalink"] for p in products], ["first", "second", "third"])
        self.assertEqual(requested[1], "https://api.gumroad.com/v2/products?page=2")
        self.assertEqual(requested[2], "https://api.gumroad.com/v2/products?page=3")

    def test_fetch_products_rejects_untrusted_next_page_url(self):
        import json
        class Response:
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self):
                return json.dumps({"success": True, "products": [], "next_page_url": "https://example.com/steal"}).encode("utf-8")
        with patch("scripts.sync_gumroad_catalog.urllib.request.urlopen", return_value=Response()):
            with self.assertRaisesRegex(RuntimeError, "unexpected Gumroad pagination URL"):
                fetch_products("test-token")

    def test_existing_product_refreshes_gumroad_canonical_fields_and_preserves_storefront_slug(self):
        product = {
            "name": "Artwork", "permalink": "artwork", "price_cents": 299,
            "currency": "usd", "published": True, "tags": ["art-decor"], "summary": "Artwork",
        }
        catalog = {"products": [{
            "name": "Curated Artwork", "permalink": "artwork", "url": "https://gumroad.com/l/artwork",
            "price_usd": 9.99, "summary": "Curated copy", "cover_url": "https://example.com/cover.jpg",
            "landing_slug": "curated-artwork", "tags": ["art-decor"], "published": True,
        }]}
        added, tag_updates, price_updates = sync([product], catalog)
        saved = catalog["products"][0]
        self.assertEqual(saved["price_usd"], 2.99)
        self.assertEqual(saved["summary"], "Artwork")
        self.assertEqual(saved["cover_url"], "https://example.com/cover.jpg")
        self.assertEqual(saved["landing_slug"], "curated-artwork")
        self.assertEqual(saved["name"], "Artwork")
        self.assertEqual(added, [])
        self.assertEqual(tag_updates, [])
        self.assertEqual(price_updates, ["Artwork"])

    def test_video_cover_is_never_used_as_an_image(self):
        from scripts.sync_gumroad_catalog import extract_cover
        self.assertEqual(extract_cover({
            "covers": [{"type": "video", "url": "https://example.com/video.mp4"}]
        }), "")

    def test_bundle_members_are_resolved_from_gumroad_names(self):
        products = [
            {"name": "Five Book Bundle", "permalink": "bundle", "price_cents": 1500, "currency": "usd", "published": True, "is_bundle": True, "summary": "A complete five book collection", "covers": [{"type": "image", "url": "https://example.com/bundle.jpg"}], "bundle_products": [{"name": "Book One"}, {"name": "Book Two"}]},
            {"name": "Book One", "permalink": "book-one", "price_cents": 500, "currency": "usd", "published": True, "summary": "First book", "covers": [{"type": "image", "url": "https://example.com/one.jpg"}]},
            {"name": "Book Two", "permalink": "book-two", "price_cents": 500, "currency": "usd", "published": True, "summary": "Second book", "covers": [{"type": "image", "url": "https://example.com/two.jpg"}]},
        ]
        catalog = {"products": []}
        sync(products, catalog)
        bundle = next(p for p in catalog["products"] if p["permalink"] == "bundle")
        self.assertEqual(bundle["bundle_contents"], ["book-one", "book-two"])
    def test_unchanged_price_is_not_reported_as_update(self):
        catalog = {"products": [{"name": "Artwork", "permalink": "artwork",
                                  "url": "https://gumroad.com/l/artwork", "price_usd": 2.99}]}
        result = sync([{"name": "Artwork", "permalink": "artwork",
                        "price_cents": 299, "currency": "usd", "published": True}], catalog)
        self.assertEqual(result[2], [])

    def test_unsupported_currency_preserves_last_verified_price(self):
        catalog = {"products": [{"name": "Artwork", "permalink": "artwork",
                                  "url": "https://gumroad.com/l/artwork", "price_usd": 4.50}]}
        result = sync([{"name": "Artwork", "permalink": "artwork",
                        "price_cents": 299, "currency": "eur", "published": True}], catalog)
        self.assertEqual(catalog["products"][0]["price_usd"], 4.50)
        self.assertEqual(result[2], [])


if __name__ == "__main__":
    unittest.main()
