#!/usr/bin/env python3
"""Regression tests for safe Gumroad price synchronization."""
import sys
import unittest
from pathlib import Path

# Running this file directly sets sys.path to tests/, not the repository root.
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.sync_gumroad_catalog import sync


class GumroadPriceSyncTests(unittest.TestCase):
    def test_existing_product_price_refreshes_without_overwriting_curated_fields(self):
        product = {
            "name": "Artwork", "permalink": "artwork", "price_cents": 299,
            "currency": "usd", "published": True, "tags": ["art-decor"],
        }
        catalog = {"products": [{
            "name": "Curated Artwork", "permalink": "artwork", "url": "https://gumroad.com/l/artwork",
            "price_usd": 9.99, "summary": "Curated copy", "cover_url": "https://example.com/cover.jpg",
            "landing_slug": "curated-artwork", "tags": ["art-decor"], "published": True,
        }]}
        added, tag_updates, price_updates = sync([product], catalog)
        saved = catalog["products"][0]
        self.assertEqual(saved["price_usd"], 2.99)
        self.assertEqual(saved["summary"], "Curated copy")
        self.assertEqual(saved["cover_url"], "https://example.com/cover.jpg")
        self.assertEqual(saved["landing_slug"], "curated-artwork")
        self.assertEqual(saved["name"], "Curated Artwork")
        self.assertEqual(added, [])
        self.assertEqual(tag_updates, [])
        self.assertEqual(price_updates, ["Curated Artwork"])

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
