#!/usr/bin/env python3
"""Regression tests for preserving sound Arabic titles and rejecting corrupted ones."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.product_title_safety import resolve_arabic_title


class ProductTitleSafetyTests(unittest.TestCase):
    def test_preserves_valid_arabic_translation(self):
        self.assertEqual(
            resolve_arabic_title("THE ART OF ELEGANCE & SERENITY", "فن الأناقة والسكينة"),
            ("فن الأناقة والسكينة", "preserved"),
        )

    def test_rejects_html_entity_corruption_and_requests_translation(self):
        self.assertEqual(
            resolve_arabic_title("THE AI POWER GAME — UNDERSTAND, ADAPT & THRIVE",
                                 "&quot; AI POWER GAME - UnderSTAND • ADAPT; THRIVE"),
            ("", "translate"),
        )

    def test_rejects_long_untranslated_english_fallback(self):
        self.assertEqual(
            resolve_arabic_title("The AI Power Game", "The AI Power Game — Understand Adapt Thrive"),
            ("", "translate"),
        )

    def test_preserves_single_word_brand_name(self):
        self.assertEqual(resolve_arabic_title("AURELLE", "AURELLE"), ("AURELLE", "preserved"))

    def test_repairs_known_malformed_entity(self):
        self.assertEqual(
            resolve_arabic_title("4K Luxury Wallpapers & Custom App Icons",
                                 "4K Luxury Wallpapers &apos; Custom App Icons"),
            ("4K Luxury Wallpapers & Custom App Icons", "repaired"),
        )

    def test_preserves_existing_non_entity_title(self):
        self.assertEqual(resolve_arabic_title("A & B", "ألف وباء"), ("ألف وباء", "preserved"))

    def test_source_title_fallback_for_new_ampersand_product(self):
        self.assertEqual(resolve_arabic_title("New A & B Collection", ""), ("New A & B Collection", "source-preserved"))

    def test_new_non_ampersand_product_requests_translation(self):
        self.assertEqual(resolve_arabic_title("New Artwork", ""), ("", "translate"))

    def test_preserves_distinct_valid_display_title(self):
        self.assertEqual(
            resolve_arabic_title("The AI Power Game", "قوة الذكاء الاصطناعي"),
            ("قوة الذكاء الاصطناعي", "preserved"),
        )


if __name__ == "__main__":
    unittest.main()
