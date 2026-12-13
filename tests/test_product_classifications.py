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
            "bfkoa": "THE FINAL FRONTIER",
        }
        known = {
            value
            for p in self.catalog["products"]
            for value in [p.get("permalink"), *(p.get("permalink_aliases") or [])]
            if value
        }
        for permalink, name in expected_new_books.items():
            if permalink not in known:
                self.catalog["products"].append({
                    "name": name,
                    "permalink": permalink,
                    "published": True,
                    "tags": [],
                })

    def test_existing_catalogue_is_classified_into_four_sections(self):
        apply_classifications(self.catalog, self.manifest)
        published = [p for p in self.catalog["products"] if p.get("published") is True]
        self.assertTrue(published)
        self.assertTrue(all(p.get("content_type") in {"art-decor", "ebook", "course", "lifestyle"} for p in published))
        # One legacy ebook plus six additional published books, including the latest
        # public Gumroad discovery (THE FINAL FRONTIER).
        self.assertEqual(sum(p["content_type"] == "ebook" for p in published), 8)
        new_book_permalinks = {"qsznm", "wdwtbf", "ylxtub", "qccitx", "bfkoa"}
        classified_new_books = {
            permalink
            for p in published if p["content_type"] == "ebook"
            for permalink in [p.get("permalink"), *(p.get("permalink_aliases") or [])]
            if permalink in new_book_permalinks
        }
        self.assertEqual(classified_new_books, new_book_permalinks)
        book = next(
            p for p in published
            if p.get("permalink") == "isbsay" or "isbsay" in p.get("permalink_aliases", [])
        )
        self.assertEqual(book["content_type"], "ebook")
        self.assertIn("ebooks", book["tags"])
        bundle = next(
            p for p in published
            if p.get("permalink") == "wydjxz"
            or "wydjxz" in p.get("permalink_aliases", [])
            or p.get("name") == "THE AI AGE — THE COMPLETE FIVE-BOOK COLLECTION"
        )
        self.assertEqual(bundle["content_type"], "ebook")
        self.assertTrue(bundle["is_bundle"])
        # Price is synchronized from Gumroad and may change independently of classification.
        self.assertIsInstance(bundle.get("price_usd"), (int, float))
        self.assertGreater(bundle["price_usd"], 0)
        self.assertEqual(len(bundle["bundle_contents"]), 5)
        self.assertTrue(book["cover_url"].startswith("https://"))
        self.assertTrue(book["url"].startswith("https://alshayebemad.gumroad.com/l/"))

    def test_phone_wallpaper_tags_are_classified_as_art_decor(self):
        catalog = {"products": [{
            "permalink": "phone-wallpaper-pack", "published": True,
            "tags": ["digital-download", "phone-wallpapers", "app-icons"],
        }]}
        applied = apply_classifications(catalog, {"products": {}})
        self.assertEqual(applied, 1)
        self.assertEqual(catalog["products"][0]["content_type"], "art-decor")
        self.assertIn("art-decor", catalog["products"][0]["tags"])

    def test_explicit_lifestyle_overrides_move_two_phone_products(self):
        products = [{"permalink": k, "published": True, "tags": ["phone-wallpapers", "art-decor"]} for k in ("THEROYALDIGITALEXPERIENCE", "4KLuxuryWallpapersCustomAppIcons")]
        manifest = {"products": {p["permalink"]: {"content_type": "lifestyle", "tags": ["lifestyle"], "override": True} for p in products}}
        apply_classifications({"products": products}, manifest)
        for product in products:
            self.assertEqual(product["content_type"], "lifestyle")
            self.assertIn("lifestyle", product["tags"])
            self.assertNotIn("art-decor", product["tags"])

    def test_gumroad_course_tag_overrides_legacy_art_fallback(self):
        catalog = {"products": [{"permalink": "course-1", "published": True, "tags": ["courses"]}]}
        applied = apply_classifications(catalog, {"products": {"course-1": {"content_type": "art-decor", "tags": ["art-decor"]}}})
        self.assertEqual(applied, 1)
        self.assertEqual(catalog["products"][0]["content_type"], "course")
        self.assertIn("courses", catalog["products"][0]["tags"])

    def test_gumroad_ebook_aliases_are_supported(self):
        for tag in ("ebooks", "digital-ebook", "digital-book"):
            catalog = {"products": [{"permalink": "book-1", "published": True, "tags": [tag]}]}
            apply_classifications(catalog, {"products": {}})
            self.assertEqual(catalog["products"][0]["content_type"], "ebook")

    def test_arabic_gumroad_course_tag_is_classified_as_course(self):
        catalog = {"products": [{
            "permalink": "AIMASTERYACADEMY", "published": True,
            "tags": ["تعلم-الآلة", "كورسات", "ذكاء-اصطناعي", "تعليم-عربي"],
        }]}
        applied = apply_classifications(catalog, {"products": {}})
        self.assertEqual(applied, 1)
        self.assertEqual(catalog["products"][0]["content_type"], "course")
        self.assertIn("courses", catalog["products"][0]["tags"])

    def test_ai_course_tag_classifies_standalone_course_but_not_an_ebook(self):
        course = {"products": [{"permalink": "ai-course-1", "published": True, "tags": ["ai-course"]}]}
        apply_classifications(course, {"products": {}})
        self.assertEqual(course["products"][0]["content_type"], "course")
        self.assertIn("courses", course["products"][0]["tags"])

        ebook = {"products": [{"permalink": "ai-ebook-1", "published": True, "tags": ["ai-course", "ebooks"]}]}
        apply_classifications(ebook, {"products": {}})
        self.assertEqual(ebook["products"][0]["content_type"], "ebook")
        self.assertIn("ebooks", ebook["products"][0]["tags"])

    def test_ai_mastery_course_01_remains_an_ebook(self):
        apply_classifications(self.catalog, self.manifest)
        product = next(p for p in self.catalog["products"] if p.get("permalink") == "AIMASTERYACADEMYCourse01")
        self.assertEqual(product["content_type"], "ebook")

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
        book = next(
            p for p in self.catalog["products"]
            if p.get("permalink") == "isbsay" or "isbsay" in p.get("permalink_aliases", [])
        )
        self.assertEqual(book["tags"].count("ebooks"), 1)

    def test_legacy_manifest_permalink_resolves_through_product_alias(self):
        catalog = {"products": [{
            "permalink": "current-link", "permalink_aliases": ["legacy-link"],
            "published": True, "tags": [],
        }]}
        manifest = {"products": {"legacy-link": {"content_type": "art-decor", "tags": ["art-decor"]}}}
        apply_classifications(catalog, manifest)
        product = catalog["products"][0]
        self.assertEqual(product["content_type"], "art-decor")
        self.assertEqual(product["permalink"], "current-link")
    def test_unknown_manifest_permalink_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "unknown catalogue permalinks"):
            apply_classifications(self.catalog, {"products": {"not-a-real-product": {"content_type": "ebook", "tags": ["ebooks"]}}})


if __name__ == "__main__":
    unittest.main()
