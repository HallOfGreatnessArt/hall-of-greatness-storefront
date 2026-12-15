#!/usr/bin/env python3
"""Generate a static, crawlable directory linking every published product landing page."""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://hallofgreatnessart.github.io/hall-of-greatness-storefront/"
CATALOG = json.loads((ROOT / "catalog-data.json").read_text(encoding="utf-8"))
PUBLISHED = [p for p in CATALOG["products"] if p.get("published") and p.get("landing_slug")]
GROUPS = [
    ("ebook", "Books &amp; Publications", "Ideas, knowledge, and perspectives for curious minds."),
    ("art-decor", "Art &amp; Decor", "Curated digital artworks and collections."),
    ("digital-lifestyle", "Digital Lifestyle", "Digital products for devices, screens, and everyday personalization."),
    ("course", "Courses", "Structured learning experiences from HALL OF GREATNESS."),
    ("digital-lifestyle", "Digital Lifestyle", "Wallpapers, custom icons, themes, and device-personalization products."),
]

def esc(value):
    return html.escape(str(value or ""), quote=True)

def render_group(kind, heading, intro):
    products = [p for p in PUBLISHED if p.get("content_type") == kind]
    if not products:
        if kind != "course":
            return ""
        return (
            '<section class="directory-section" id="courses">'
            f'<h2>{heading} <span>(Coming soon)</span></h2>'
            f'<p class="section-intro">{intro}</p>'
            '<p class="empty-state">This space is reserved for upcoming HALL OF GREATNESS courses. New learning experiences will appear here when published.</p>'
            '</section>'
        )
    items = []
    for product in sorted(products, key=lambda p: p["name"].casefold()):
        slug = product["landing_slug"].strip("/")
        items.append(
            '<li class="product-item">'
            f'<a href="../landing/{esc(slug)}/">{esc(product["name"].strip())}</a>'
            f'<p>{esc(product.get("summary", "").strip())}</p>'
            '</li>'
        )
    return (
        '<section class="directory-section">'
        f'<h2>{heading} <span>({len(products)})</span></h2>'
        f'<p class="section-intro">{intro}</p>'
        f'<ul class="product-list">{"".join(items)}</ul>'
        '</section>'
    )

def main():
    directory_url = BASE + "products/"
    total = len(PUBLISHED)
    group_html = "".join(render_group(*group) for group in GROUPS)
    list_items = [
        {"@type": "ListItem", "position": position, "name": p["name"].strip(),
         "url": BASE + "landing/" + p["landing_slug"].strip("/") + "/"}
        for position, p in enumerate(PUBLISHED, start=1)
    ]
    structured_data = json.dumps(
        {"@context": "https://schema.org", "@type": "CollectionPage",
         "name": "All Products | HALL OF GREATNESS", "url": directory_url,
         "mainEntity": {"@type": "ItemList", "itemListElement": list_items}},
        ensure_ascii=False, separators=(",", ":")
    ).replace("</", "<\\/")
    document = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>All Products | HALL OF GREATNESS</title>
<meta name="description" content="Browse all {total} published books, original art, digital lifestyle products, and upcoming courses from HALL OF GREATNESS. Explore each product page and its story.">
<link rel="canonical" href="{directory_url}">
<meta property="og:type" content="website">
<meta property="og:title" content="All Products | HALL OF GREATNESS">
<meta property="og:description" content="Browse all {total} published books, original art, digital lifestyle products, and upcoming courses from HALL OF GREATNESS.">
<meta property="og:url" content="{directory_url}">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="All Products | HALL OF GREATNESS">
<meta name="twitter:description" content="Browse all {total} published digital artworks, e-books, and courses from HALL OF GREATNESS.">
<script type="application/ld+json">{structured_data}</script>
<style>
:root{{--bg:#11110f;--panel:#1c1a16;--ink:#f4efe4;--muted:#b9af9c;--gold:#d8b66b;--line:#40382b}}
*{{box-sizing:border-box}}
body{{margin:0;background:radial-gradient(ellipse at 50% -20%,#493a20,transparent 50%),var(--bg);color:var(--ink);font:16px/1.7 Arial,sans-serif}}
.wrap{{width:min(1000px,calc(100% - 36px));margin:0 auto}}
header,footer{{display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap;padding:22px 0;border-bottom:1px solid var(--line)}}
footer{{border-top:1px solid var(--line);border-bottom:0;color:var(--muted);font-size:12px}}
.brand{{font:18px Georgia;letter-spacing:3px;color:var(--ink);text-decoration:none}}
.brand span{{color:var(--gold)}}
.back,footer a{{color:var(--gold);text-decoration:none}}
main{{padding:42px 0 58px}}
.eyebrow{{color:var(--gold);font-size:11px;letter-spacing:3px;text-transform:uppercase}}
h1{{font:clamp(36px,6vw,58px)/1.1 Georgia;font-weight:400;margin:12px 0}}
.lead{{max-width:760px;color:var(--muted);font:18px/1.8 Georgia;margin:0 0 34px}}
.directory-section{{padding:28px 0;border-top:1px solid var(--line)}}
h2{{font:30px Georgia;font-weight:400;margin:0 0 8px}}
h2 span{{font:14px Arial;color:var(--gold)}}
.section-intro{{color:var(--muted);margin:0 0 18px}}
.product-list{{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}}
.product-item{{min-width:0;padding:15px 17px;background:var(--panel);border:1px solid var(--line);border-radius:8px}}
.product-item a{{color:var(--gold);font:19px/1.35 Georgia;text-decoration:none}}
.product-item a:hover,footer a:hover{{text-decoration:underline}}
.product-item p{{color:var(--muted);font-size:13px;line-height:1.6;margin:8px 0 0}}
@media(max-width:620px){{.product-list{{grid-template-columns:1fr}}header{{padding:16px 0}}main{{padding:30px 0 42px}}h2{{font-size:26px}}.lead{{font-size:16px}}}}
</style>
</head>
<body><div class="wrap">
<header>
<a class="brand" href="../index.html">HALL OF <span>GREATNESS</span></a>
<a class="back" href="../index.html">← Return to the gallery</a>
</header>
<main>
<div class="eyebrow">Discover the collection</div>
<h1>Explore Every Product</h1>
<p class="lead">A complete directory of {total} published products from HALL OF GREATNESS. Explore original art, e-books, courses, wallpapers, custom icons, and device-personalization collections.</p>
{group_html}
</main>
<footer>
<span>HALL OF GREATNESS · Meaningful art. Lasting presence.</span>
<a href="../index.html">Return to the gallery</a>
</footer>
</div></body>
</html>
'''
    target = ROOT / "products" / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(document, encoding="utf-8")
    print(f"Generated crawlable product directory: {total} direct product links at {target}")

if __name__ == "__main__":
    main()
