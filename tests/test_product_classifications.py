#!/usr/bin/env python3
"""Regression tests for the four-section Gumroad product taxonomy."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.apply_product_classifications import apply_classifications


class ProductClassificationTests(unittest.TestCase):
    def setUp(self):
        self.catalog = json.loads((ROOT / "catalog-data.json").read_text(encoding="utf-8"))
        self.manifest = json.loads((ROOT / "product-classifications.json").read_text(encoding="utf-8"))
        # Keep the regression fixture stable both before and after public Gumroad
        # discovery. The four books are imported during CI and synthesized here
        # only when running the test directly against the checked-in base catalogue.
        expected_new_books = {
            "qsznm": "The AI Black Box",
            "wdwtbf": "The Humanity Test",
            "ylxtub": "THE ALGORITHM EMPIRE",
            "qccitx": "THE LAST JOB",
        }
        known = {p.get("permalink") for p in self.catalog["products"]}
        for permalink, name in expected_new_books.items():
            if permalink not in known:
                self.catalog["products"].append({
                    "name": name,
                    "permalink": permalink,
                    "published": True,
                    "tags": [],
                })

    def test_existing_catalogue_is_classified_into_all_four_sections(self):
        apply_classifications(self.catalog, self.manifest)
        published = [p for p in self.catalog["products"] if p.get("published") is True]
        self.assertTrue(published)
        self.assertTrue(all(p.get("content_type") in {"art-decor", "ebook", "course", "digital-lifestyle"} for p in published))
        # One legacy ebook, four newly imported books, the collection, and THE FINAL FRONTIER.
        self.assertEqual(sum(p["content_type"] == "ebook" for p in published), 7)
        new_book_permalinks = {"qsznm", "wdwtbf", "ylxtub", "qccitx"}
        classified_new_books = {
            p["permalink"] for p in published if p["content_type"] == "ebook"
        } & new_book_permalinks
        self.assertEqual(classified_new_books, new_book_permalinks)
        book = next(p for p in published if p["permalink"] == "isbsay")
        self.assertEqual(book["content_type"], "ebook")
        self.assertIn("ebooks", book["tags"])
        bundle = next(p for p in published if p["permalink"] == "wydjxz")
        self.assertEqual(bundle["content_type"], "ebook")
        self.assertTrue(bundle["is_bundle"])
        # Price is synchronized from Gumroad and may change independently of classification.
        self.assertIsInstance(bundle.get("price_usd"), (int, float))
        self.assertGreater(bundle["price_usd"], 0)
        self.assertEqual(len(bundle["bundle_contents"]), 5)
        self.assertTrue(book["cover_url"].startswith("https://"))
        self.assertTrue(book["url"].startswith("https://alshayebemad.gumroad.com/l/"))
        course = next(p for p in published if p["permalink"] == "dcmuye")
        self.assertEqual(course["content_type"], "course")
        self.assertEqual(course["price_usd"], 4.99)
        self.assertEqual(course["product_details"]["reading_formats"], "One EPUB digital book")
        self.assertIn("not a video course", course["full_description"].lower())
        self.assertEqual(sum(p["content_type"] == "course" for p in published), 1)
        self.assertEqual(sum(p["content_type"] == "digital-lifestyle" for p in published), 2)


    def test_all_new_catalogue_artwork_products_have_manifest_fallbacks(self):
        apply_classifications(self.catalog, self.manifest)
        for permalink in ("wcgqob", "idekm", "xlyziq", "mpjth", "hlwczy", "rlvhbo", "kvdyrb", "utvkva", "nmewgt", "gadozo", "dynbtp"):
            product = next(p for p in self.catalog["products"] if p.get("permalink") == permalink)
            self.assertEqual(product["content_type"], "art-decor")
            self.assertIn("art-decor", product["tags"])

    def test_digital_lifestyle_products_are_classified_in_their_own_section(self):
        apply_classifications(self.catalog, self.manifest)
        for permalink in ("qaffby", "issoog"):
            product = next(p for p in self.catalog["products"] if p.get("permalink") == permalink)
            self.assertEqual(product["content_type"], "digital-lifestyle")
            self.assertIn("digital-lifestyle", product["tags"])

    def test_final_frontier_is_classified_as_an_ebook(self):
        apply_classifications(self.catalog, self.manifest)
        product = next(p for p in self.catalog["products"] if p.get("permalink") == "bfkoa")
        self.assertEqual(product["content_type"], "ebook")
        self.assertIn("ebooks", product["tags"])

    def test_gumroad_course_tag_overrides_legacy_art_fallback(self):
        catalog = {"products": [{"permalink": "course-1", "published": True, "tags": ["courses"]}]}
        applied = apply_classifications(catalog, {"products": {"course-1": {"content_type": "art-decor", "tags": ["art-decor"]}}})
        self.assertEqual(applied, 1)
        self.assertEqual(catalog["products"][0]["content_type"], "course")
        self.assertIn("courses", catalog["products"][0]["tags"])

    def test_ai_course_tag_overrides_epub_delivery_format_tag(self):
        catalog = {"products": [{
            "permalink": "dcmuye",
            "published": True,
            "tags": ["technology", "digital-book", "ai-education", "ai-course", "arabic-ebook"],
        }]}
        manifest = {"products": {"dcmuye": {"content_type": "course", "tags": ["courses"]}}}
        apply_classifications(catalog, manifest)
        product = catalog["products"][0]
        self.assertEqual(product["content_type"], "course")
        self.assertIn("courses", product["tags"])
        self.assertIn("digital-book", product["tags"])

    def test_gumroad_ebook_aliases_are_supported(self):
        for tag in ("ebooks", "digital-ebook", "digital-book"):
            catalog = {"products": [{"permalink": "book-1", "published": True, "tags": [tag]}]}
            apply_classifications(catalog, {"products": {}})
            self.assertEqual(catalog["products"][0]["content_type"], "ebook")


    def test_digital_lifestyle_manifest_fallback_and_gumroad_tag(self):
        catalog = {"products": [
            {"permalink": "legacy-phone-kit", "published": True, "tags": ["phone-wallpapers"]},
            {"permalink": "new-phone-kit", "published": True, "tags": ["digital-assets", "smartphone"]},
        ]}
        manifest = {"products": {
            "legacy-phone-kit": {"content_type": "digital-lifestyle", "tags": ["digital-lifestyle"]},
            "new-phone-kit": {"content_type": "digital-lifestyle", "tags": ["digital-lifestyle"]},
        }}
        apply_classifications(catalog, manifest)
        self.assertTrue(all(p["content_type"] == "digital-lifestyle" for p in catalog["products"]))
        self.assertTrue(all("digital-lifestyle" in p["tags"] for p in catalog["products"]))

    def test_unknown_tags_fail_closed_and_do_not_guess_a_section(self):
        catalog = {"products": [{"permalink": "unknown-1", "published": True, "tags": ["miscellaneous"]}]}
        apply_classifications(catalog, {"products": {}})
        self.assertNotIn("content_type", catalog["products"][0])

    def test_conflicting_section_tags_fail_closed(self):
        catalog = {"products": [{"permalink": "conflict-1", "published": True, "tags": ["ebooks", "courses"]}]}
        with self.assertRaisesRegex(ValueError, "Conflicting section tags"):
            apply_classifications(catalog, {"products": {}})

    def test_application_is_idempotent(self):
        apply_classifications(self.catalog, self.manifest)
        apply_classifications(self.catalog, self.manifest)
        book = next(p for p in self.catalog["products"] if p["permalink"] == "isbsay")
        self.assertEqual(book["tags"].count("ebooks"), 1)

    def test_unknown_manifest_permalink_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "unknown catalogue permalinks"):
            apply_classifications(self.catalog, {"products": {"not-a-real-product": {"content_type": "ebook", "tags": ["ebooks"]}}})


if __name__ == "__main__":
    unittest.main()
