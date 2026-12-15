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
        if "qaffby" not in known:
            self.catalog["products"].append({"name":"4K Luxury Wallpapers & Custom App Icons","permalink":"qaffby","published":True,"price_usd":6,"url":"https://alshayebemad.gumroad.com/l/4KLuxuryWallpapersCustomAppIcons","tags":["phone-wallpapers","app-icons"]})
        for permalink, name in expected_new_books.items():
            if permalink not in known:
                self.catalog["products"].append({
                    "name": name,
                    "permalink": permalink,
                    "published": True,
                    "tags": [],
                })

    def test_existing_catalogue_is_classified_into_all_four_sections(self):
        source_tags_by_permalink = {
            p["permalink"]: list(p.get("tags", []))
            for p in self.catalog["products"]
            if p.get("permalink")
        }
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
        self.assertEqual(book["tags"], source_tags_by_permalink["isbsay"])
        self.assertNotIn("ebooks", book["tags"])
        bundle = next(p for p in published if p["permalink"] == "wydjxz")
        self.assertEqual(bundle["content_type"], "ebook")
        self.assertTrue(bundle["is_bundle"])
        # Price is synchronized from Gumroad and may change independently of classification.
        self.assertIsInstance(bundle.get("price_usd"), (int, float))
        self.assertGreater(bundle["price_usd"], 0)
        self.assertEqual(len(bundle["bundle_contents"]), 5)
        lifestyle = next(p for p in published if p["permalink"] == "qaffby")
        self.assertEqual(lifestyle["content_type"], "digital-lifestyle")
        self.assertEqual(lifestyle["category"], "Digital Lifestyle")
        self.assertIn("digital-lifestyle", lifestyle["tags"])
        course = next(p for p in published if p["permalink"] == "dcmuye")
        self.assertEqual(course["content_type"], "course")
        self.assertEqual(len(course["tags"]), 10)
        self.assertNotIn("courses", course["tags"])
        self.assertTrue(book["cover_url"].startswith("https://"))
        self.assertTrue(book["url"].startswith("https://alshayebemad.gumroad.com/l/"))

    def test_device_customization_tags_are_supported(self):
        catalog = {"products": [{"permalink": "device-kit", "published": True, "tags": ["phone-wallpapers", "app-icons"]}]}
        apply_classifications(catalog, {"products": {}})
        self.assertEqual(catalog["products"][0]["content_type"], "digital-lifestyle")
        self.assertEqual(catalog["products"][0]["tags"], ["phone-wallpapers", "app-icons"])

    def test_digital_lifestyle_tag_is_supported(self):
        catalog = {"products": [{"permalink": "phone-kit", "published": True, "tags": ["digital-lifestyle"]}]}
        apply_classifications(catalog, {"products": {}})
        self.assertEqual(catalog["products"][0]["content_type"], "digital-lifestyle")

    def test_gumroad_course_tag_overrides_legacy_art_fallback(self):
        catalog = {"products": [{"permalink": "course-1", "published": True, "tags": ["courses"]}]}
        applied = apply_classifications(catalog, {"products": {"course-1": {"content_type": "art-decor", "tags": ["art-decor"]}}})
        self.assertEqual(applied, 1)
        self.assertEqual(catalog["products"][0]["content_type"], "course")
        self.assertEqual(catalog["products"][0]["tags"], ["courses"])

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
        self.assertEqual(product["tags"], ["technology", "digital-book", "ai-education", "ai-course", "arabic-ebook"])
        self.assertIn("digital-book", product["tags"])

    def test_source_tags_are_preserved_without_synthetic_taxonomy_tags(self):
        source_tags = ["technology", "digital-book", "ai-course"]
        catalog = {"products": [{"permalink": "course-1", "published": True, "tags": list(source_tags)}]}
        apply_classifications(catalog, {"products": {}})
        self.assertEqual(catalog["products"][0]["tags"], source_tags)
        self.assertEqual(catalog["products"][0]["content_type"], "course")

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
        self.assertEqual([p["tags"] for p in catalog["products"]], [["phone-wallpapers"], ["digital-assets", "smartphone"]])

    def test_unknown_tags_fail_closed_and_do_not_guess_a_section(self):
        catalog = {"products": [{"permalink": "unknown-1", "published": True, "tags": ["miscellaneous"]}]}
        apply_classifications(catalog, {"products": {}})
        self.assertNotIn("content_type", catalog["products"][0])

    def test_conflicting_section_tags_fail_closed(self):
        catalog = {"products": [{"permalink": "conflict-1", "published": True, "tags": ["ebooks", "courses"]}]}
        with self.assertRaisesRegex(ValueError, "Conflicting section tags"):
            apply_classifications(catalog, {"products": {}})

    def test_application_is_idempotent(self):
        source_tags_by_permalink = {
            p["permalink"]: list(p.get("tags", []))
            for p in self.catalog["products"]
            if p.get("permalink")
        }
        apply_classifications(self.catalog, self.manifest)
        apply_classifications(self.catalog, self.manifest)
        book = next(p for p in self.catalog["products"] if p["permalink"] == "isbsay")
        self.assertEqual(book["content_type"], "ebook")
        self.assertEqual(book["tags"], source_tags_by_permalink["isbsay"])

    def test_unknown_manifest_permalink_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "unknown catalogue permalinks"):
            apply_classifications(self.catalog, {"products": {"not-a-real-product": {"content_type": "ebook", "tags": ["ebooks"]}}})


if __name__ == "__main__":
    unittest.main()
