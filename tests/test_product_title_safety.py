#!/usr/bin/env python3
"""Regression tests for preserving Arabic product titles."""
import sys
import unittest
from pathlib import Path

# Tests run as standalone scripts in GitHub Actions; expose repository root.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.product_title_safety import resolve_arabic_title


class ProductTitleSafetyTests(unittest.TestCase):
    def test_preserves_existing_arabic_translation_for_ampersand_source(self):
        title, action = resolve_arabic_title(
            "THE ART OF ELEGANCE & SERENITY", "فن الأناقة والسكينة"
        )
        self.assertEqual(title, "فن الأناقة والسكينة")
        self.assertEqual(action, "preserved")

    def test_repairs_only_known_malformed_entity(self):
        title, action = resolve_arabic_title(
            "4K Luxury Wallpapers & Custom App Icons",
            "4K Luxury Wallpapers &apos; Custom App Icons",
        )
        self.assertEqual(title, "4K Luxury Wallpapers & Custom App Icons")
        self.assertEqual(action, "repaired")

    def test_repairs_html_quoted_corruption_by_restoring_exact_source_title(self):
        title, action = resolve_arabic_title(
            "THE AI POWER GAME — UNDERSTAND • ADAPT • THRIVE",
            "&quot; AI POWER GAME - UnderSTAND • ADAPT; THRIVE",
        )
        self.assertEqual(title, "THE AI POWER GAME — UNDERSTAND • ADAPT • THRIVE")
        self.assertEqual(action, "repaired")

    def test_preserves_existing_non_entity_title(self):
        title, action = resolve_arabic_title("A & B", "ألف وباء")
        self.assertEqual(title, "ألف وباء")
        self.assertEqual(action, "preserved")

    def test_source_title_fallback_for_new_ampersand_product(self):
        title, action = resolve_arabic_title("New A & B Collection", "")
        self.assertEqual(title, "New A & B Collection")
        self.assertEqual(action, "source-preserved")

    def test_new_non_ampersand_product_requests_translation(self):
        title, action = resolve_arabic_title("New Artwork", "")
        self.assertEqual(title, "")
        self.assertEqual(action, "translate")


if __name__ == "__main__":
    unittest.main()
