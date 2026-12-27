import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "translate_landing_locales.py"
SPEC = importlib.util.spec_from_file_location("landing_translate", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class RecordingTranslator:
    def __init__(self):
        self.calls = []

    def translate(self, text):
        self.calls.append(text)
        # Deliberately hostile to placeholder-like strings: if protected
        # source ever reaches this translator, it will be modified.
        return "TR:" + text.replace("HOGPROTECTTOKEN", "CORRUPTEDTOKEN")


class TranslationSafetyTests(unittest.TestCase):
    def test_protected_spans_never_reach_translator(self):
        source = (
            "Hello <strong>world</strong> &amp; "
            "https://example.com/path العربية বাংলা हिन्दी "
            "ไทย 日本語 한국어 فارسی اردو 😀"
        )
        translator = RecordingTranslator()
        result = MODULE.translate_long_text(source, translator, "xx")

        self.assertTrue(translator.calls)
        submitted = "".join(translator.calls)
        for protected in (
            "<strong>", "</strong>", "&amp;", "https://example.com/path",
            "العربية", "বাংলা", "हिन्दी", "ไทย", "日本語", "한국어",
            "فارسی", "اردو", "😀",
        ):
            self.assertIn(protected, result)
            self.assertNotIn(protected, submitted)
        self.assertNotIn("HOGPROTECTTOKEN", submitted)
        self.assertNotIn("CORRUPTEDTOKEN", result)

    def test_markup_url_unicode_and_emoji_keep_exact_order(self):
        source = "Start <b>العربية</b> then https://example.com 😀 end"
        result = MODULE.translate_long_text(source, RecordingTranslator(), "xx")
        ordered = ["<b>", "العربية", "</b>", "https://example.com", "😀"]
        positions = [result.index(item) for item in ordered]
        self.assertEqual(positions, sorted(positions))

    def test_preserves_newlines_and_whitespace(self):
        source = "First paragraph.\n\nSecond paragraph!\n  Third line."
        result = MODULE.translate_long_text(source, RecordingTranslator(), "xx")
        self.assertEqual(result.count("\n"), source.count("\n"))
        self.assertIn("\n\n", result)
        self.assertTrue(result.endswith("  Third line.") or result.endswith("  Third line.TR:"))

    def test_long_text_chunks_reassemble_without_loss(self):
        source = "A sentence. " * 100
        chunks = MODULE.split_translation_chunks(source, limit=80)
        self.assertGreater(len(chunks), 1)
        self.assertEqual("".join(chunks), source)
        self.assertTrue(all(len(chunk) <= 80 for chunk in chunks))

    def test_single_unbroken_token_is_not_corrupted(self):
        source = "X" * 500
        chunks = MODULE.split_translation_chunks(source, limit=80)
        self.assertEqual("".join(chunks), source)


    def test_punctuation_and_digit_only_segments_never_reach_argos(self):
        class EmptyOnCallTranslator:
            def __init__(self):
                self.calls = []

            def translate(self, text):
                self.calls.append(text)
                return ""

        translator = EmptyOnCallTranslator()
        for source in ("।\n\n", "২০", "  — …  ", "１２３"):
            self.assertEqual(
                MODULE.translate_long_text(source, translator, "ru"),
                source,
            )
        self.assertEqual(translator.calls, [])

    def test_punctuation_between_protected_scripts_is_preserved(self):
        class EmptyOnCallTranslator:
            def __init__(self):
                self.calls = []

            def translate(self, text):
                self.calls.append(text)
                return ""

        translator = EmptyOnCallTranslator()
        source = "। العربية ।"
        self.assertEqual(
            MODULE.translate_long_text(source, translator, "ru"),
            source,
        )
        self.assertEqual(translator.calls, [])

    def test_unchanged_prose_detection_ignores_whitespace_and_case(self):
        self.assertTrue(MODULE._is_unchanged_text("Original\n copy", " original copy "))
        self.assertFalse(MODULE._is_unchanged_text("Original copy", "Translated copy"))
    def test_arabic_only_source_is_not_misclassified_as_unchanged_english(self):
        source = "عمل فني رقمي يحتفي بالهدوء والتوازن"
        self.assertEqual(MODULE._extract_latin_prose(source), "")
        self.assertFalse(MODULE._has_untranslated_latin_prose(source, source))

    def test_mixed_arabic_and_english_checks_only_english_prose(self):
        source = "THE ART OF STILLNESS\\nعمل فني رقمي يحتفي بالهدوء"
        translated = "EL ARTE DE LA QUIETUD\\nعمل فني رقمي يحتفي بالهدوء"
        self.assertFalse(MODULE._has_untranslated_latin_prose(source, translated))
        self.assertTrue(MODULE._has_untranslated_latin_prose(source, source))

    def test_arabic_source_segments_are_excluded_from_latin_quality_comparison(self):
        source = "Original English copy — النص العربي الأصلي"
        translated = "Texto traducido — النص العربي الأصلي"
        self.assertFalse(MODULE._has_untranslated_latin_prose(source, translated))


    def test_single_unbroken_token_is_not_corrupted(self):
        source = "X" * 500
        chunks = MODULE.split_translation_chunks(source, limit=80)
        self.assertEqual("".join(chunks), source)


if __name__ == "__main__":
    unittest.main()
