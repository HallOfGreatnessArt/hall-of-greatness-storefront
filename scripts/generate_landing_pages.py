#!/usr/bin/env python3
"""Generate missing HALL OF GREATNESS landing pages from the verified catalogue.

Existing hand-crafted landing pages are intentionally preserved.
"""
import hashlib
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
    content_type = product.get("content_type", "art-decor")
    is_ebook = content_type == "ebook"
    is_course = content_type == "course"
    is_digital = is_ebook or is_course
    is_bundle = bool(product.get("is_bundle"))
    if is_course:
        subtitle = "A structured digital learning experience from HALL OF GREATNESS"
        digital_note = "This is a digital course. No physical item will be shipped. After purchase, Gumroad provides access to the course materials included with this product. Please review the course details before purchase."
        story_heading = "Course overview"
        story_title = "A clear path from concepts to practical understanding."
        story_support = "Explore the learning goals, topics, and course materials described below."
        placement_heading = "Learning experience"
        placement_title = "Learn at your own pace"
        placement_copy = "A digital learning resource designed to support structured study and continued exploration."
        closing_title = "Take the next step in your learning."
        closing_copy = "Choose a learning experience that supports your goals and start building new skills."
        footer_label = "Digital course · Access through Gumroad"
        image_alt = f"{title} digital course cover"
    elif is_ebook and is_bundle:
        subtitle = "The complete five-book collection on artificial intelligence"
        digital_note = "This is a digital book bundle. No physical books will be shipped. After purchase, access the five books and their included digital materials through your Gumroad library. Each title remains a separate product within the collection."
        story_heading = "Collection overview"
        story_title = "Five books. One connected journey."
        story_support = "Discover the ideas and perspectives brought together in this complete digital collection."
        placement_heading = "A connected reading journey"
        placement_title = "Five perspectives on the AI age"
        placement_copy = "Explore the five individual books included in this collection and follow their connected themes."
        closing_title = "Explore the complete collection."
        closing_copy = "Bring five complementary perspectives on artificial intelligence into one reading journey."
        footer_label = "Five-book digital collection · Instant access through Gumroad"
        image_alt = f"{title} digital book collection cover"
    elif is_ebook:
        subtitle = "A digital book from HALL OF GREATNESS Publishing"
        digital_note = "This is a digital ebook. No physical book will be shipped. After purchase, Gumroad provides access to the digital files included with this product. Please review the included file details and usage terms before purchase."
        story_heading = "Book overview"
        story_title = "Ideas worth exploring. Knowledge with purpose."
        story_support = "Discover the subject, themes, and perspective developed throughout this book."
        placement_heading = "About this book"
        placement_title = "A focused reading experience"
        placement_copy = "Explore the topics, chapter structure, and intended readership described in the product details."
        closing_title = "Make room for new ideas."
        closing_copy = "Choose a subject worth exploring and begin your next reading journey."
        footer_label = "Digital ebook · Instant download through Gumroad"
        image_alt = f"{title} digital book cover"
    else:
        subtitle = "An original digital artwork from HALL OF GREATNESS"
        digital_note = "This is a digital artwork product. No physical artwork or frame will be shipped. After purchase, Gumroad provides access to the digital files included with this product. Please review the supplied file specifications and license before printing or using the artwork."
        story_heading = "The meaning behind the artwork"
        story_title = "More than decoration. A feeling that stays."
        story_support = "Created for people who want their surroundings to reflect a story, a memory, a value, or a sense of beauty."
        placement_heading = "Where it belongs"
        placement_title = "Art that finds its place"
        placement_copy = USAGE.get(category, USAGE["Global"])
        closing_title = "Let your space tell a story."
        closing_copy = "Choose art that reflects what you value—and let its meaning live with you."
        footer_label = "Digital artwork · Instant download through Gumroad"
        image_alt = f"{title} digital artwork"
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
.note{{font-size:12px;color:var(--muted);margin-top:12px}}.section{{padding:42px 0;border-top:1px solid var(--line)}}.section h2{{font:34px Georgia;font-weight:400;margin:8px 0 16px}}.section p{{max-width:820px;color:var(--muted);font:18px/1.85 Georgia}}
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
<div class="price">{money(product["price_usd"])} <span style="font:12px Arial;color:var(--muted)">· {"Digital learning" if is_course else "Digital book" if is_ebook else "Digital artwork"}</span></div>
<a class="btn" href="{esc(url)}" target="_blank" rel="noopener noreferrer">{"Explore the Course ↗" if is_course else "Explore the E-Book ↗" if is_ebook else "Explore &amp; Get the Artwork ↗"}</a><p class="note">Secure checkout and digital delivery on Gumroad.</p></div>
<div class="art"><img src="{esc(cover)}" alt="{esc(image_alt)}" loading="eager" fetchpriority="high"></div></section>
<section class="section"><div class="eyebrow">{esc(story_heading)}</div><h2>{esc(story_title)}</h2><p>{esc(summary)}</p><p>{esc(story_support)}</p></section>
{f"""<section class="section" id="full-description" data-hog-full-description><div class="eyebrow">{esc("Complete product overview" if is_digital else "Complete artwork story")}</div><h2>Full product description</h2>{full_description_html or f"<p>{esc(summary)}</p>"}</section>"""}
{f"""<section class="section" id="product-details"><div class="eyebrow">What is included</div><h2>Product specifications</h2>{details_html}</section>""" if details_html else ""}
{contents_html}
<section class="section"><div class="eyebrow">{esc(placement_heading)}</div><h2>{esc(placement_title)}</h2><p>{esc(placement_copy)}</p></section>
<section class="section"><div class="eyebrow">Before you purchase</div><h2>Digital download details</h2><p>{esc(digital_note)}</p></section>
<section class="closing"><h2>{esc(closing_title)}</h2><p>{esc(closing_copy)}</p><a class="btn" href="{esc(url)}" target="_blank" rel="noopener noreferrer">{"Explore the course ↗" if is_course else "Get the e-book ↗" if is_ebook else "Get the artwork ↗"}</a></section>
</main>
<footer><span><strong>HALL OF GREATNESS</strong><br>{"Knowledge. Ideas. Discovery." if is_digital else "Art with a Soul. A Message Without Borders."}</span><span>{esc(footer_label)}</span></footer>
</div><script src="../../assets/utm-attribution.js" defer></script></body></html>'''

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
# Build a compact per-product locale manifest from existing, source-matched copy.
# This prevents product pages from offering a language that has no translation.
LANGUAGES = json.loads((ROOT / "locales" / "languages.json").read_text(encoding="utf-8"))["languages"]
UI_SOURCE = (ROOT / "assets" / "i18n.js").read_text(encoding="utf-8")
ui_match = re.search(r"const M=(\{[\s\S]*?\});\nconst map=", UI_SOURCE)
if not ui_match:
    raise SystemExit("Cannot read existing gallery UI locale strings.")
ENGLISH_UI = json.loads(ui_match.group(1)).get("en", {})
REQUIRED_UI = [key for key in ENGLISH_UI if key.startswith("landing")]
def product_locale_keys(product):
    return list(dict.fromkeys(
        str(value).strip()
        for value in [product.get("permalink"), *(product.get("permalink_aliases") or [])]
        if value
    ))


def safe_translation_text(value, minimum):
    return (
        isinstance(value, str)
        and minimum <= len(value.strip()) <= 12000
        and not re.search(r"(.)\1{5,}", value, re.I)
        and not re.search(
            r"add to wishlist|powered by gumroad|more from this creator|explore our collection|^\s*(?:share|compartir|partager|поделиться)\s*$",
            value, re.I | re.M
        )
    )


def find_locale_entry(locale_data, section, keys):
    dictionary = locale_data.get(section) or {}
    return next((dictionary[key] for key in keys if isinstance(dictionary.get(key), dict)), {})


locale_cache = {}
availability = {}
aliases = {}
for product in PRODUCTS.values():
    permalink = product["permalink"]
    keys = product_locale_keys(product)
    aliases[permalink] = [key for key in keys if key != permalink]
    is_ebook = product.get("content_type") == "ebook"
    ebook_key = next((key for key in keys if key in EBOOK_COPY), None) if is_ebook else None
    fields = {key: product.get(key) for key in ("summary", "full_description", "category") if product.get(key)}
    fields["product_details"] = product.get("product_details") or {}
    product_hash = hashlib.sha256(
        json.dumps(fields, ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()
    ebook_hash = (
        hashlib.sha256(json.dumps(EBOOK_COPY[ebook_key].get("en", {}), ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
        if ebook_key else None
    )
    codes = ["en"]
    for language in LANGUAGES:
        code = language.get("code")
        if not code or code == "en" or language.get("available") is False:
            continue
        if code not in locale_cache:
            locale_path = ROOT / "locales" / f"{code}.json"
            try:
                locale_cache[code] = json.loads(locale_path.read_text(encoding="utf-8")) if locale_path.exists() else {}
            except (OSError, json.JSONDecodeError):
                locale_cache[code] = {}
        locale_data = locale_cache[code]
        localized_ui = locale_data.get("ui") or {}
        ui_complete = (
            locale_data.get("_ui_reviewed") is True
            and locale_data.get("_ui_translation_status") == "editorially-reviewed"
            and bool(REQUIRED_UI)
            and all(
                isinstance(localized_ui.get(key), str)
                and localized_ui[key].strip()
                and localized_ui[key] != ENGLISH_UI.get(key)
                for key in REQUIRED_UI
            )
        )
        if not ui_complete:
            continue
        if is_ebook and ebook_key:
            item = find_locale_entry(locale_data, "ebooks", keys)
            required_fields = {
                "title": 1, "subtitle": 8, "strapline": 8, "overview": 80,
                "audience": 30, "cta": 8, "format": 8, "structure": 3, "delivery": 8
            }
            product_copy_complete = (
                item.get("_source_hash") == ebook_hash
                and item.get("_translation_status") == "editorially-reviewed"
                and all(safe_translation_text(item.get(field), minimum) for field, minimum in required_fields.items())
                and all(
                    isinstance(item.get(field), list)
                    and all(safe_translation_text(value, 10) for value in item[field])
                    for field in ("explore", "takeaways", "package")
                )
            )
        else:
            item = find_locale_entry(locale_data, "products", keys)
            product_copy_complete = (
                item.get("_source_hash") == product_hash
                and item.get("_translation_status") == "editorially-reviewed"
                and safe_translation_text(item.get("summary"), 20)
                and safe_translation_text(item.get("full_description"), 40)
            )
        if product_copy_complete:
            codes.append(code)
    availability[permalink] = codes

manifest_path = ROOT / "locales" / "product-language-availability.json"
manifest_path.write_text(
    json.dumps({"version": 2, "products": availability, "aliases": aliases}, ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8",
)
print(f"Generated product language availability for {len(availability)} published products.")

