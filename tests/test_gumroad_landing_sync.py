import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.gumroad_landing_sync import refresh_landing_html


class GumroadLandingSyncTests(unittest.TestCase):
    def test_refreshes_source_fields_and_preserves_curated_sections(self):
        page = """<!doctype html><html><head>
<title>Old title | HALL OF GREATNESS</title>
<meta name="description" content="Old summary">
<meta property="og:title" content="Old title">
<meta property="og:description" content="Old summary">
<meta property="og:image" content="https://cdn.example/old.jpg">
<meta property="product:price:amount" content="5.00">
<script type="application/ld+json" id="product-jsonld">{"name":"Old title","description":"Old summary","image":["https://cdn.example/old.jpg"],"offers":{"url":"https://alshayebemad.gumroad.com/l/old","price":"5.00"}}</script>
</head><body>
<h1 data-hog-title>Old title</h1>
<p class="desc" data-hog-summary>Old summary</p>
<div class="art"><img src="https://cdn.example/old.jpg" alt="Old title"></div>
<section id="full-description"><div>Keep this section heading</div><h2>Story</h2><p>Old long copy</p></section>
<div class="price">$5.00</div>
<a class="btn" href="https://alshayebemad.gumroad.com/l/old">Buy</a>
<section id="custom-curated"><p>Do not remove</p></section>
</body></html>"""
        product = {
            "name": "New official title",
            "summary": "New official summary",
            "full_description": "First official paragraph.\n\nSecond official paragraph.",
            "cover_url": "https://cdn.example/new.jpg",
            "url": "https://alshayebemad.gumroad.com/l/new",
            "price_usd": 2.5,
        }
        updated = refresh_landing_html(page, product)
        self.assertIn("<h1 data-hog-title>New official title</h1>", updated)
        self.assertIn("New official summary", updated)
        self.assertIn("https://cdn.example/new.jpg", updated)
        self.assertIn("https://alshayebemad.gumroad.com/l/new", updated)
        self.assertIn("$2.50", updated)
        self.assertIn('"price": "2.50"', updated)
        self.assertIn("Second official paragraph.", updated)
        self.assertIn('id="custom-curated"', updated)
        self.assertIn("Do not remove", updated)
        self.assertNotIn("Old title", updated)
        self.assertNotIn("Old long copy", updated)


    def test_refreshes_gumroad_additional_details_and_preserves_section_heading(self):
        page = """<html><body>
<section id="product-details" data-hog-product-details>
<div class="eyebrow">Product specifications</div><h2>Product details</h2>
<p>Old detail</p></section>
<section id="custom-curated"><p>Keep this module</p></section>
</body></html>"""
        updated = refresh_landing_html(page, {
            "product_details": {
                "product_type": "Digital ebook",
                "structure": "15 chapters",
                "author": "EMAD ALSHAYEB",
            }
        })
        self.assertIn("Product details</h2>", updated)
        self.assertIn("Digital ebook", updated)
        self.assertIn("15 chapters", updated)
        self.assertIn("EMAD ALSHAYEB", updated)
        self.assertNotIn("Old detail", updated)
        self.assertIn("Keep this module", updated)

    def test_inserts_product_details_when_missing(self):
        updated = refresh_landing_html("<html><body><section class=\"closing\">Buy</section></body></html>", {
            "product_details": {"delivery": "Instant digital download"}
        })
        self.assertIn('id="product-details" data-hog-product-details', updated)
        self.assertIn("Instant digital download", updated)

    def test_short_official_summary_updates_visible_copy_but_preserves_seo_description(self):
        page = '<html><head><meta name="description" content="A carefully written search description with sufficient length to meet SEO requirements."></head><body><p data-hog-summary>Old visible summary.</p></body></html>'
        updated = refresh_landing_html(page, {"summary": "A concise Gumroad summary."})
        self.assertIn("A concise Gumroad summary.", updated)
        self.assertIn("A carefully written search description with sufficient length to meet SEO requirements.", updated)

    def test_does_not_replace_external_links_or_unmarked_titles(self):
        page = '<html><head><title>Keep title</title></head><body><h1>Curated heading</h1><a href="https://example.com">External</a></body></html>'
        product = {
            "name": "Official name",
            "url": "https://alshayebemad.gumroad.com/l/official",
        }
        updated = refresh_landing_html(page, product)
        self.assertIn("<h1>Curated heading</h1>", updated)
        self.assertIn('href="https://example.com"', updated)
        self.assertIn("<title>Official name | HALL OF GREATNESS</title>", updated)


    def test_course_01_removes_only_the_inaccurate_five_book_bundle_notice(self):
        page = """<html><body><h1 data-hog-title>Course 01</h1>
<section class="section"><div class="eyebrow">Before you purchase</div>
<h2>Digital download details</h2>
<p>This is a digital book bundle. No physical books will be shipped. After purchase, access the five books and their included digital materials through your Gumroad library. Each title remains a separate product within the collection.</p>
</section>
<section id="reading-experience"><p>Keep the reading experience.</p></section>
</body></html>"""
        updated = refresh_landing_html(page, {
            "permalink": "AIMASTERYACADEMYCourse01",
            "product_details": {},
        })
        self.assertNotIn("This is a digital book bundle", updated)
        self.assertNotIn("five books", updated)
        self.assertIn('data-hog-title', updated)
        self.assertIn("<h1", updated)
        self.assertIn('id="reading-experience"', updated)
        self.assertIn("Keep the reading experience.", updated)
        self.assertNotIn('id="product-details"', updated)

    def test_course_01_without_gumroad_details_does_not_invent_specifications(self):
        page = '<html><body><section id="curated"><p>Keep this section.</p></section></body></html>'
        updated = refresh_landing_html(page, {
            "permalink": "AIMASTERYACADEMYCourse01",
            "product_details": {},
        })
        self.assertNotIn('id="product-details"', updated)
        self.assertIn("Keep this section.", updated)

    def test_bundle_notice_is_not_removed_from_other_products(self):
        page = """<html><body><section><div class="eyebrow">Before you purchase</div>
<h2>Digital download details</h2>
<p>This is a digital book bundle. After purchase, access the five books through your Gumroad library.</p>
</section></body></html>"""
        updated = refresh_landing_html(page, {"permalink": "ANOTHERPRODUCT"})
        self.assertIn("This is a digital book bundle", updated)


if __name__ == "__main__":
    unittest.main()
