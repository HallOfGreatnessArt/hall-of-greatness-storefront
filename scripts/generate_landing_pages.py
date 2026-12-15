#!/usr/bin/env python3
"""Generate missing HALL OF GREATNESS landing pages from the verified catalogue.

Existing hand-crafted landing pages are intentionally preserved.
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT / "catalog-data.json").read_text(encoding="utf-8"))
EBOOK_COPY = json.loads((ROOT / "ebook-copy.json").read_text(encoding="utf-8"))
PRODUCTS = {p["permalink"]: p for p in CATALOG["products"] if p.get("published")}
USAGE = {
    "Humanity": "A meaningful focal point for homes, offices, educational spaces, galleries, and places where human stories matter.",
    "Heritage": "A distinctive addition to homes, private studies, offices, galleries, museums, hotels, and cultural spaces.",
    "Elegance": "A refined accent for living rooms, bedrooms, offices, boutique hotels, wellness spaces, and considered interiors.",
    "Global": "An expressive statement for homes, creative studios, offices, hospitality spaces, and interiors shaped by imagination.",
    "Collection": "A coordinated art collection for homes, offices, hotels, galleries, reception areas, and curated interiors.",
    "Digital Lifestyle": "A polished digital experience for smartphones, tablets, computers, and the personal spaces where everyday technology becomes part of your style.",
}

def esc(value):
    return html.escape(html.unescape(str(value or "")), quote=True)

def money(value):
    return f"${float(value):,.2f}"

def render(product):
    title = product["name"].strip()
    summary = product["summary"].strip()
    if len(summary) < 70 or summary == ".":
        editorial = EBOOK_COPY.get(product.get("permalink"), {}).get("en", {})
        summary = editorial.get("overview", "").strip() or editorial.get("strapline", "").strip() or title
    meta_description = summary if len(summary) <= 160 else summary[:157].rsplit(" ", 1)[0].rstrip(" ,;:") + "..."
    full_description = product.get("full_description", "").strip()
    full_description = re.sub(r"^\s*Share\s*(?:\r?\n)+", "", full_description, flags=re.I)
    description_paragraphs = [part.strip() for part in full_description.split("\n\n") if part.strip()]
    full_description_html = "".join(f"<p>{esc(part)}</p>" for part in description_paragraphs)
    product_details = product.get("product_details", {})
    detail_labels = {
        "files_included": "Files included",
        "product_type": "Product type",
        "delivery": "Delivery",
        "physical_item": "Physical item",
        "printing": "Printing",
        "usage": "Usage and license",
        "bundle_item_count": "Collection contents",
    }
    details_html = "".join(
        f'<p><strong>{esc(detail_labels.get(key, key.replace("_", " ").title()))}:</strong> {esc(value)}</p>'
        for key, value in product_details.items() if value
    )
    cover = product["cover_url"].strip()
    url = product["url"].strip()
    slug = product["landing_slug"].strip()
    category = product.get("category", "Digital Art")
    is_bundle = bool(product.get("is_bundle"))
    canonical = f"https://hallofgreatnessart.github.io/hall-of-greatness-storefront/landing/{slug}/"
    contents = product.get("bundle_contents", [])
    items = []
    for permalink in contents:
        item = PRODUCTS.get(permalink)
        if item:
            items.append(f'<li><a href="../{esc(item["landing_slug"])}/">{esc(item["name"].strip())}</a></li>')
    contents_html = ""
    if is_bundle:
        bundle_heading = "Inside this five-book collection" if product.get("content_type") == "ebook" else "Inside this collection"
        bundle_title = "Five books. One connected journey." if product.get("content_type") == "ebook" else "One collection. Many stories."
        bundle_intro = "Explore the five individual books included in this collection. Each title examines a different dimension of the AI age, and together they form a connected reading journey." if product.get("content_type") == "ebook" else "Explore the individual artworks included in this curated collection. Each piece has its own character, while together they create a richer visual journey."
        contents_html = f"""
<section class="section">
  <div class="eyebrow">{bundle_heading}</div>
  <h2>{bundle_title}</h2>
  <p>{bundle_intro}</p>
  <ul class="contents">{''.join(items)}</ul>
</section>"""
    lifestyle = product.get("content_type") == "digital-lifestyle"
    subtitle = ("The complete five-book collection on artificial intelligence" if product.get("content_type") == "ebook" else "A curated collection of meaningful digital artworks") if is_bundle else ("A digital book from HALL OF GREATNESS" if product.get("content_type") == "ebook" else "A guided educational learning product from HALL OF GREATNESS" if product.get("content_type") == "course" else "A digital lifestyle collection for personal device customization" if lifestyle else "An original digital artwork from HALL OF GREATNESS")
    digital_note = "This is a digital book bundle. No physical books will be shipped. After purchase, access the five books and their included digital materials through your Gumroad library. Each title remains a separate product within the collection." if product.get("content_type") == "ebook" else "This educational product is delivered as the digital files listed in its product specifications. Review the delivery format before purchase. No physical item will be shipped." if product.get("content_type") == "course" else "This is a digital device-customization product. No physical item will be shipped. After purchase, download the supplied wallpaper and icon files and follow the included setup guide. Compatibility and customization steps may vary by device and operating system; review the product specifications and personal-use license before purchase." if lifestyle else "This is a digital product. No physical artwork or frame will be shipped. After purchase, Gumroad provides access to the files included with this product. Please review the supplied file specifications and license before printing or using the artwork."
    story_heading = "A guided learning experience." if product.get("content_type") == "course" else "Ideas worth understanding. Knowledge worth keeping." if product.get("content_type") == "ebook" else "A more personal digital experience." if lifestyle else "More than decoration. A feeling that stays."
    story_copy = "Explore structured ideas and practical knowledge through a focused digital learning experience." if product.get("content_type") == "course" else "Explore the subject at your own pace with a digital edition designed for convenient reading and reference." if product.get("content_type") == "ebook" else "Created for people who want their everyday devices to reflect their taste and personality. Bring a coordinated visual identity to the screens you use every day." if lifestyle else "Created for people who want their surroundings to reflect a story, a memory, a value, or a sense of beauty. Let this work become part of the atmosphere you create and the feeling you want your space to hold."
    closing_heading = "Turn knowledge into practical capability." if product.get("content_type") == "course" else "Make room for new ideas." if product.get("content_type") == "ebook" else "Make every screen feel like yours." if lifestyle else "Let your space tell a story."
    closing_copy = "Explore the course materials and apply what you learn at your own pace." if product.get("content_type") == "course" else "Choose a subject worth exploring and begin your next reading journey." if product.get("content_type") == "ebook" else "Choose a coordinated look for your phone and make everyday digital moments feel more personal." if lifestyle else "Choose art that reflects what you value—and let its meaning live with you."
    cta_text = "Explore the Learning Experience" if product.get("content_type") == "course" else "Explore & Get the E-Book" if product.get("content_type") == "ebook" else "Explore & Get the Digital Set" if lifestyle else "Explore & Get the Artwork"
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="{esc(meta_description)}">
<meta name="theme-color" content="#11110f">
<link rel="canonical" href="{esc(canonical)}">
<meta property="og:type" content="product"><meta property="og:title" content="{esc(title)} | HALL OF GREATNESS">
<meta property="og:description" content="{esc(summary[:250])}"><meta property="og:image" content="{esc(cover)}">
<meta property="product:price:amount" content="{float(product["price_usd"]):.2f}"><meta property="product:price:currency" content="USD">
<title>{esc(title)} | HALL OF GREATNESS</title>
<style>
:root{{--bg:#11110f;--panel:#1d1a15;--ink:#f5efe3;--muted:#c0b5a2;--gold:#dfbd75;--line:#493d2b}}
*{{box-sizing:border-box}}body{{margin:0;background:radial-gradient(ellipse at 50% -15%,#554222 0,transparent 48%),var(--bg);color:var(--ink);font:16px/1.7 Arial,sans-serif}}
.wrap{{width:min(1080px,92%);margin:auto}}header{{padding:22px 0;border-bottom:1px solid var(--line);display:flex;justify-content:space-between;gap:12px;align-items:center;flex-wrap:wrap}}
.brand{{font:17px Georgia;letter-spacing:3px;color:var(--ink);text-decoration:none}}.brand span,footer strong{{color:var(--gold)}}header a.back{{color:var(--muted);font-size:12px;text-decoration:none}}
.hero{{display:grid;grid-template-columns:1.05fr .95fr;gap:42px;align-items:center;padding:64px 0}}.eyebrow{{color:var(--gold);font-size:10px;letter-spacing:4px;text-transform:uppercase}}
.hero h1{{font:clamp(38px,5vw,64px)/1.08 Georgia;margin:18px 0}}.sub{{font:italic 21px/1.5 Georgia;color:#efd99e}}.desc{{color:var(--muted);font:18px/1.85 Georgia}}
.art{{border:1px solid var(--line);padding:10px;background:var(--panel);box-shadow:0 22px 70px #0008}}.art img{{width:100%;display:block;max-height:650px;object-fit:contain}}
.price{{font:28px Georgia;color:var(--gold);margin:18px 0}}.btn{{display:inline-block;padding:15px 23px;background:var(--gold);color:#17140e;text-decoration:none;text-transform:uppercase;letter-spacing:1.2px;font-size:11px;font-weight:bold}}
.note{{font-size:12px;color:var(--muted);margin-top:12px}}.section{{padding:42px 0;border-top:1px solid var(--line)}}.section h2{{font:34px Georgia;font-weight:400;margin:8px 0 16px}}.section p{{max-width:820px;color:var(--muted);font:18px/1.85 Georgia;overflow-wrap:anywhere;word-break:normal}}\n/* Product descriptions may contain long checkout URLs and multilingual text. */\n.desc,.contents li,.contents a{{overflow-wrap:anywhere;word-break:normal}}
.contents{{columns:2;max-width:850px;padding-left:22px;color:var(--muted)}}.contents li{{padding:5px 0;break-inside:avoid}}.contents a{{color:#efd99e;text-decoration:none}}.closing{{text-align:center;padding:54px 12px 68px}}.closing h2{{font:clamp(30px,4vw,46px) Georgia;font-weight:400}}.closing p{{color:var(--muted);font:18px Georgia;max-width:650px;margin:0 auto 24px}}
footer{{padding:24px 0;border-top:1px solid var(--line);display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;color:var(--muted);font-size:12px}}
@media(max-width:760px){{.hero{{grid-template-columns:1fr;gap:24px;padding:42px 0}}.art{{max-width:620px;margin:auto}}.hero h1{{font-size:44px}}.sub{{font-size:19px}}.contents{{columns:1}}}}\n
/* Consistent mobile usability */
html{{scroll-padding-top:16px;-webkit-text-size-adjust:100%}}
body{{min-width:320px;overflow-x:hidden}}
img{{max-width:100%;height:auto}}
a:focus-visible,.btn:focus-visible{{outline:3px solid var(--gold);outline-offset:3px}}
header a.back,.btn{{min-height:44px;display:inline-flex;align-items:center;justify-content:center}}
@media(max-width:760px){{
 .wrap{{width:calc(100% - 32px)}}
 header{{padding:16px 0;gap:10px}}
 .brand{{font-size:15px;letter-spacing:2px}}
 header a.back{{font-size:12px;padding:8px 0}}
 .hero{{padding:32px 0;gap:22px}}
 .hero h1{{font-size:clamp(34px,8vw,44px);line-height:1.12;overflow-wrap:anywhere}}
 .eyebrow{{font-size:10px;letter-spacing:2px;line-height:1.5}}
 .desc,.section p{{font-size:16px;line-height:1.75}}
 .art{{width:100%;padding:7px}}
 .art img{{width:100%;height:auto;max-height:none;object-fit:contain}}
 .btn{{width:100%;text-align:center;padding:14px 16px;line-height:1.45}}
 .section{{padding:30px 0}}
 .section h2,.room-showcase h2{{font-size:clamp(25px,6vw,30px);line-height:1.2}}
 .purchase-strip,.print-panel{{grid-template-columns:1fr}}
 .purchase-chip{{text-align:left}}
 .artwork-display{{min-height:0;padding:18px 10px}}
 .artwork-frame{{max-width:100%;padding:6px}}
 .room-artwork{{max-width:100%;max-height:60vh;width:auto}}
 .closing{{padding:38px 10px 48px}}
 .closing p{{font-size:16px;line-height:1.65}}
 footer{{font-size:11px;line-height:1.6}}
}}
html[dir="rtl"] body{{text-align:right}}
html[dir="rtl"] header,html[dir="rtl"] footer{{direction:rtl}}
html[dir="rtl"] .hero,html[dir="rtl"] .section{{direction:rtl;text-align:right}}
html[dir="rtl"] .hero-copy{{text-align:right}}
html[dir="rtl"] .contents{{padding-left:0;padding-right:22px}}
html[dir="rtl"] .purchase-chip{{text-align:right}}
html[dir="rtl"] .btn{{direction:rtl}}
html[dir="rtl"] .closing{{text-align:center}}

</style></head>
<body><div class="wrap">
<header><a class="brand" href="../../index.html">HALL OF <span>GREATNESS</span></a><a class="back" href="../../index.html">← Return to the gallery</a></header>
<main>
<section class="hero"><div><div class="eyebrow">{esc(category)} · HALL OF GREATNESS</div><h1>{esc(title)}</h1><div class="sub">{esc(subtitle)}</div><p class="desc">{esc(summary)}</p>
<div class="price">{money(product["price_usd"])} <span style="font:12px Arial;color:var(--muted)">· Digital download</span></div>
<a class="btn" href="{esc(url)}" target="_blank" rel="noopener noreferrer">{esc(cta_text)} ↗</a><p class="note">Secure checkout and digital delivery on Gumroad.</p></div>
<div class="art"><img src="{esc(cover)}" alt="{esc(title)} digital artwork" loading="eager" fetchpriority="high"></div></section>
<section class="section"><div class="eyebrow">The experience</div><h2>{esc(story_heading)}</h2><p>{esc(summary)}</p><p>{esc(story_copy)}</p></section>
{f"""<section class="section" id="full-description"><div class="eyebrow">Complete artwork story</div><h2>Full product description</h2>{full_description_html}</section>""" if full_description_html else ""}
{f"""<section class="section" id="product-details"><div class="eyebrow">What is included</div><h2>Product specifications</h2>{details_html}</section>""" if details_html else ""}
{contents_html}
<section class="section"><div class="eyebrow">{("Reading and reference" if product.get("content_type") == "ebook" else "Learning in practice" if product.get("content_type") == "course" else "Everyday personalization" if lifestyle else "Where it belongs")}</div><h2>{("A digital edition for curious minds" if product.get("content_type") == "ebook" else "Knowledge made practical" if product.get("content_type") == "course" else "A more personal digital world" if lifestyle else "Art that finds its place")}</h2><p>{esc(("Read on compatible devices and keep the edition available as a useful reference." if product.get("content_type") == "ebook" else "Explore the included educational materials and follow the learning path described in the product details." if product.get("content_type") == "course" else "Bring a coordinated visual identity to compatible devices and screens." if lifestyle else USAGE.get(category, USAGE["Global"])))}</p></section>
<section class="section"><div class="eyebrow">Before you purchase</div><h2>Digital download details</h2><p>{esc(digital_note)}</p></section>
<section class="closing"><h2>{esc(closing_heading)}</h2><p>{esc(closing_copy)}</p><a class="btn" href="{esc(url)}" target="_blank" rel="noopener noreferrer">Get {esc(title)} ↗</a></section>
</main>
<footer><span><strong>HALL OF GREATNESS</strong><br>Art with a Soul. A Message Without Borders.</span><span>Digital artwork · Instant download through Gumroad</span></footer>
</div></body></html>'''

created = 0
for product in CATALOG["products"]:
    if not product.get("published"):
        continue
    for field in ("landing_slug", "cover_url", "summary", "url", "permalink"):
        if not product.get(field):
            raise SystemExit(f'Missing {field} for {product.get("name")}')
    target = ROOT / "landing" / product["landing_slug"] / "index.html"
    if target.exists():
        continue
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(render(product), encoding="utf-8")
    created += 1
print(f"Generated {created} new landing pages; existing custom pages were preserved.")
