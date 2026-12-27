import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "build_landing_locale_manifest.py"
SPEC = importlib.util.spec_from_file_location("landing_gallery_locale_reuse", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class GalleryLocaleReuseTests(unittest.TestCase):
    def test_registry_uses_exact_available_gallery_language_codes(self):
        source = json.loads((ROOT / "locales" / "languages.json").read_text(encoding="utf-8"))
        registry, _ = MODULE.build()
        actual = [item["code"] for item in registry["languages"]]
        expected = ["en"] + [
            item["code"] for item in source["languages"]
            if item.get("available") is True and item.get("code") != "en"
            and MODULE.load_locale(item["code"])
        ]
        self.assertEqual(actual, expected)
        self.assertIn("zh-CN", actual)
        self.assertIn("zh-TW", actual)
        self.assertNotIn("zh", actual)
        self.assertNotIn("pt-BR", actual)

    def test_product_availability_requires_matching_product_or_ebook_entry(self):
        _, manifest = MODULE.build()
        catalog = json.loads((ROOT / "catalog-data.json").read_text(encoding="utf-8"))
        published = [p for p in catalog["products"] if p.get("published") is True]
        self.assertEqual(set(manifest["products"]), {p["permalink"] for p in published})
        for product in published:
            keys = [product["permalink"], *(product.get("permalink_aliases") or [])]
            section = "ebooks" if product.get("content_type") == "ebook" else "products"
            for code in manifest["products"][product["permalink"]]:
                if code in ("en", "ar"):
                    continue
                data = MODULE.load_locale(code)
                item = MODULE.entry_for(data.get(section), keys)
                self.assertTrue(MODULE.complete_entry(item, section == "ebooks"),
                                (product["permalink"], code))

    def test_every_product_keeps_english_fallback_and_arabic_is_limited_to_previous_coverage(self):
        previous = json.loads((ROOT / "landing-locales" / "product-language-availability.json").read_text(encoding="utf-8"))
        _, manifest = MODULE.build()
        for permalink, codes in manifest["products"].items():
            self.assertIn("en", codes)
            self.assertEqual("ar" in codes, "ar" in previous["products"].get(permalink, []))

    def test_language_variants_are_not_aliased(self):
        registry, manifest = MODULE.build()
        codes = {item["code"] for item in registry["languages"]}
        self.assertNotIn("zh", codes)
        self.assertNotIn("pt-BR", codes)
        self.assertIn("zh-CN", codes)
        self.assertIn("zh-TW", codes)
        self.assertIn("pt", codes)
        self.assertTrue(all("en" in values for values in manifest["products"].values()))

    def test_landing_loader_reads_shared_locale_files_and_keeps_auto_and_saved_choice(self):
        source = (ROOT / "assets" / "landing-i18n.js").read_text(encoding="utf-8")
        self.assertIn('const localePath="locales/"+encodeURIComponent(lang)+".json";', source)
        self.assertIn('localStorage.getItem("hog-language")', source)
        self.assertIn("navigator.languages", source)
        self.assertIn('const initial=(saved&&saved!=="auto")', source)
        self.assertNotIn('landing-locales/"+encodeURIComponent(lang)', source)


if __name__ == "__main__":
    unittest.main()
