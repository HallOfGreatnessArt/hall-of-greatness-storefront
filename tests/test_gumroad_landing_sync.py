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


if __name__ == "__main__":
    unittest.main()
