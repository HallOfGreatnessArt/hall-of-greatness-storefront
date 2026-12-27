import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "translate_landing_locales.py"
SPEC = importlib.util.spec_from_file_location("landing_translate", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)

class FakeTranslator:
    def translate(self, text):
        return "TR:" + text

class TranslationSafetyTests(unittest.TestCase):
    def test_preserves_markup_entities_urls_mixed_scripts_and_emoji(self):
        source = "Hello <strong>world</strong> &amp; https://example.com العربية বাংলা 日本語 😀"
        result = MODULE.translate_long_text(source, FakeTranslator(), "xx")
        for token in ("<strong>", "</strong>", "&amp;", "https://example.com", "العربية", "বাংলা", "日本語", "😀"):
            self.assertIn(token, result)

    def test_preserves_newlines(self):
        source = "First paragraph.\n\nSecond paragraph!"
        result = MODULE.translate_long_text(source, FakeTranslator(), "xx")
        self.assertEqual(result.count("\n"), source.count("\n"))

    def test_long_text_chunks_reassemble_without_loss(self):
        source = "A sentence. " * 100
        chunks = MODULE.split_translation_chunks(source, limit=80)
        self.assertGreater(len(chunks), 1)
        self.assertEqual("".join(chunks), source)
        self.assertTrue(all(len(chunk) <= 80 for chunk in chunks))

if __name__ == "__main__":
    unittest.main()