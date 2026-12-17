#!/usr/bin/env python3
"""Regression tests for safe Gumroad price synchronization."""
import sys
import unittest
from unittest.mock import patch
from pathlib import Path

# Running this file directly sets sys.path to tests/, not the repository root.
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.sync_gumroad_catalog import fetch_product_details, fetch_products, extract_product_details, sync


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


    def test_fetch_product_details_reads_canonical_product_record(self):
        import json
        class Response:
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self):
                return json.dumps({"success": True, "product": {
                    "id": "product-id==", "summary": "Current Gumroad summary",
                    "additional_details": [{"name": "Key themes", "value": "Trust and clarity"}],
                }}).encode("utf-8")
        requested = []
        def fake_urlopen(request, timeout):
            requested.append(request.full_url)
            return Response()
        with patch("scripts.sync_gumroad_catalog.urllib.request.urlopen", side_effect=fake_urlopen):
            product = fetch_product_details("test-token", "product-id==")
        self.assertEqual(product["summary"], "Current Gumroad summary")
        self.assertIn("/v2/products/product-id%3D%3D", requested[0])

    def test_extract_product_details_preserves_all_gumroad_detail_fields(self):
        product = {"additional_details": [
            {"name": "Product type", "value": "Digital ebook"},
            {"name": "Key themes", "value": "Human dignity and agency"},
            {"name": "Audience", "value": "Readers and educators"},
        ]}
        self.assertEqual(extract_product_details(product), {
            "product_type": "Digital ebook",
            "key_themes": "Human dignity and agency",
            "audience": "Readers and educators",
        })

    def test_sync_refreshes_additional_details_from_gumroad(self):
        product = {
            "id": "detail-id", "name": "Book", "permalink": "book",
            "price_cents": 700, "currency": "usd", "published": True,
            "additional_details": [
                {"name": "Product type", "value": "Digital ebook"},
                {"name": "Structure", "value": "15 chapters"},
                {"name": "Author", "value": "EMAD ALSHAYEB"},
            ],
        }
        catalog = {"products": [{
            "product_id": "detail-id", "name": "Book", "permalink": "book",
            "url": "https://alshayebemad.gumroad.com/l/book", "price_usd": 7.00,
            "summary": "Existing summary", "full_description": "Existing description",
            "cover_url": "https://cdn.example/book.jpg", "landing_slug": "book",
            "product_details": {"product_type": "Old value"}, "published": True,
        }]}
        result = sync([product], catalog)
        self.assertEqual(catalog["products"][0]["product_details"], {
            "product_type": "Digital ebook", "structure": "15 chapters",
            "author": "EMAD ALSHAYEB",
        })
        self.assertEqual(result[3], ["Book"])

    def test_existing_product_syncs_authoritative_name_and_price_while_preserving_storefront_fields(self):
        product = {
            "name": "Artwork", "permalink": "artwork", "price_cents": 299,
            "currency": "usd", "published": True, "tags": ["art-decor"],
        }
        catalog = {"products": [{
            "name": "Curated Artwork", "permalink": "artwork", "url": "https://gumroad.com/l/artwork",
            "price_usd": 9.99, "summary": "Curated copy", "cover_url": "https://example.com/cover.jpg",
            "landing_slug": "curated-artwork", "tags": ["art-decor"], "published": True,
        }]}
        added, tag_updates, price_updates, content_updates = sync([product], catalog)
        saved = catalog["products"][0]
        self.assertEqual(saved["price_usd"], 2.99)
        self.assertEqual(saved["summary"], "Curated copy")
        self.assertEqual(saved["cover_url"], "https://example.com/cover.jpg")
        self.assertEqual(saved["landing_slug"], "curated-artwork")
        self.assertEqual(saved["name"], "Artwork")
        self.assertEqual(added, [])
        self.assertEqual(tag_updates, [])
        self.assertEqual(price_updates, ["Artwork"])
        self.assertEqual(content_updates, ["Artwork"])

    def test_existing_product_refreshes_name_description_cover_and_url_but_keeps_landing_slug(self):
        product = {
            "id": "gumroad-id-1", "name": "Official New Title", "permalink": "official-new-title",
            "short_url": "https://alshayebemad.gumroad.com/l/official-new-title",
            "description": "<p>Official first paragraph with enough detail.</p><p>Official second paragraph.</p>",
            "summary": "Official summary from Gumroad", "thumbnail_url": "https://cdn.example/new-cover.jpg",
            "price_cents": 500, "currency": "usd", "published": True, "tags": ["art-decor"],
        }
        catalog = {"products": [{
            "product_id": "gumroad-id-1", "name": "Old Title", "permalink": "old-title",
            "url": "https://alshayebemad.gumroad.com/l/old-title", "price_usd": 5.00,
            "summary": "Old summary", "full_description": "Old description",
            "cover_url": "https://cdn.example/old-cover.jpg", "landing_slug": "stable-landing-path",
            "tags": ["art-decor"], "published": True,
        }]}
        added, tag_updates, price_updates, content_updates = sync([product], catalog)
        saved = catalog["products"][0]
        self.assertEqual(added, [])
        self.assertEqual(saved["name"], "Official New Title")
        self.assertEqual(saved["permalink"], "old-title")
        self.assertIn("official-new-title", saved["permalink_aliases"])
        self.assertEqual(saved["url"], "https://alshayebemad.gumroad.com/l/official-new-title")
        self.assertEqual(saved["summary"], "Official summary from Gumroad")
        self.assertIn("Official second paragraph.", saved["full_description"])
        self.assertEqual(saved["cover_url"], "https://cdn.example/new-cover.jpg")
        self.assertEqual(saved["landing_slug"], "stable-landing-path")
        self.assertEqual(content_updates, ["Official New Title"])

    def test_new_product_import_contains_full_description_and_source_id(self):
        product = {
            "id": "new-id", "name": "New Artwork", "permalink": "new-artwork",
            "short_url": "https://alshayebemad.gumroad.com/l/new-artwork",
            "description": "<p>A full product description with useful detail.</p><p>Second paragraph.</p>",
            "summary": "A useful summary for the new artwork.",
            "thumbnail_url": "https://cdn.example/new-art.jpg",
            "price_cents": 200, "currency": "usd", "published": True,
            "tags": ["art-decor"],
        }
        catalog = {"products": []}
        added, _, _, content_updates = sync([product], catalog)
        self.assertEqual(added, ["New Artwork"])
        saved = catalog["products"][0]
        self.assertEqual(saved["product_id"], "new-id")
        self.assertIn("Second paragraph.", saved["full_description"])
        self.assertEqual(content_updates, [])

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
