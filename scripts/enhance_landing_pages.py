#!/usr/bin/env python3
"""Apply buyer guidance and a clean, proportion-preserving artwork display to landing pages.

The catalogue cover is never cropped, stretched, or duplicated as two different mockups.
"""
import hashlib
import html
import json
import re
from gumroad_landing_sync import refresh_landing_html
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parents[1]

STYLE = """
/* Buyer clarity and print guidance */
.purchase-strip{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:-12px 0 38px}
.purchase-chip{border:1px solid var(--line);background:var(--panel);padding:13px 15px;text-align:center;color:#e8ddca;font-size:12px;letter-spacing:.3px}
.purchase-chip strong{display:block;color:var(--gold);font:16px Georgia;margin-bottom:3px}
.print-panel{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin:22px 0 8px}
.print-step{border:1px solid var(--line);background:var(--panel);padding:18px}
.print-step b{display:block;color:var(--gold);font:18px Georgia;margin-bottom:7px}
.print-step p{font:14px/1.7 Arial,sans-serif!important;margin:0;color:var(--muted)}
.digital-reminder{font-size:13px!important;border-left:2px solid var(--gold);padding:10px 16px;background:#1d1a15}

/* Clean artwork display: retain the image's native aspect ratio and avoid black letterboxing */
.room-showcase{padding:42px 0 54px;border-top:1px solid var(--line)}
.room-showcase .room-intro{text-align:center;max-width:720px;margin:0 auto 24px}
.room-showcase h2{font:34px Georgia;font-weight:400;margin:8px 0 12px}
.room-showcase .room-intro p{color:var(--muted);font:16px/1.7 Georgia}
.artwork-display{min-height:300px;display:flex;align-items:center;justify-content:center;padding:28px 18px;background:radial-gradient(ellipse at 50% 35%,#e6d9c2 0%,#c8b89d 58%,#8d7b62 100%);border:1px solid #8b7552;box-shadow:inset 0 0 55px #38281722}
.artwork-frame{display:inline-flex;align-items:center;justify-content:center;max-width:92%;padding:12px;background:linear-gradient(135deg,#fff1d3,#9a7139 24%,#f1dfb9 48%,#75512c 75%,#e6c88f);box-shadow:0 16px 34px #24190d70,0 2px 5px #fff9 inset}
.room-artwork{display:block;width:auto;height:auto;max-width:min(100%,520px);max-height:440px;object-fit:contain;background:transparent;box-shadow:0 0 0 1px #6f5735}
@media(max-width:760px){
 .purchase-strip,.print-panel{grid-template-columns:1fr;gap:8px}
 .purchase-chip{text-align:left}.print-step{padding:15px}
 .artwork-display{min-height:240px;padding:18px 10px}
 .artwork-frame{max-width:96%;padding:8px}
 .room-artwork{max-width:100%;max-height:360px}
 .room-showcase h2{font-size:29px}
}

/* Consistent mobile usability */
html{scroll-padding-top:16px;-webkit-text-size-adjust:100%}
body{min-width:320px;overflow-x:hidden}
img{max-width:100%;height:auto}
a:focus-visible,.btn:focus-visible{outline:3px solid var(--gold);outline-offset:3px}
header a.back,.btn{min-height:44px;display:inline-flex;align-items:center;justify-content:center}
@media(max-width:760px){
 .wrap{width:calc(100% - 32px)}
 header{padding:16px 0;gap:10px;flex-wrap:wrap}
 .brand{font-size:15px;letter-spacing:2px}
 header a.back{font-size:12px;padding:8px 0}
 .hero{padding:32px 0;gap:22px}
 .hero h1{font-size:clamp(34px,8vw,44px);line-height:1.12;overflow-wrap:anywhere}
 .eyebrow{font-size:10px;letter-spacing:2px;line-height:1.5}
 .desc,.section p{font-size:16px;line-height:1.75}
 .art{width:100%;padding:7px}
 .art img{width:100%;height:auto;max-height:none;object-fit:contain}
 .btn{width:100%;text-align:center;padding:14px 16px;line-height:1.45}
 .section{padding:30px 0}
 .section h2,.room-showcase h2{font-size:clamp(25px,6vw,30px);line-height:1.2}
 .purchase-strip,.print-panel{grid-template-columns:1fr}
 .purchase-chip{text-align:left}
 .artwork-display{min-height:0;padding:18px 10px}
 .artwork-frame{max-width:100%;padding:6px}
 .room-artwork{max-width:100%;max-height:60vh;width:auto}
 .closing{padding:38px 10px 48px}
 .closing p{font-size:16px;line-height:1.65}
 footer{font-size:11px;line-height:1.6}
}

/* RTL support for Arabic product landing pages */
html[dir="rtl"] body{text-align:right}
html[dir="rtl"] header,html[dir="rtl"] footer{direction:rtl}
html[dir="rtl"] .hero,html[dir="rtl"] .section{direction:rtl;text-align:right}
html[dir="rtl"] .hero-copy{text-align:right}
html[dir="rtl"] .contents{padding-left:0;padding-right:22px}
html[dir="rtl"] .purchase-chip{text-align:right}
html[dir="rtl"] .print-step{text-align:right}
html[dir="rtl"] .digital-reminder{border-left:0;border-right:2px solid var(--gold)}
html[dir="rtl"] .language-label{margin-left:0;margin-right:auto}
html[dir="rtl"] #hog-page-language{direction:rtl;text-align:right}
html[dir="rtl"] .btn{direction:rtl}
html[dir="rtl"] .closing{text-align:center}

"""

STRIP = """
<div class="purchase-strip" aria-label="Digital product information">
  <div class="purchase-chip"><strong>Digital download</strong>Access your files after checkout</div>
  <div class="purchase-chip"><strong>Print your way</strong>Choose a size suited to your space</div>
  <div class="purchase-chip"><strong>Made to display</strong>For homes, studios, and meaningful spaces</div>
</div>
"""

DETAILS = """
<section class="section" id="printing">
  <div class="eyebrow">From download to display</div>
  <h2>Make the artwork part of your space</h2>
  <div class="print-panel">
    <div class="print-step"><b>01 · Purchase</b><p>Complete your secure checkout on Gumroad. Your purchase is for a digital product.</p></div>
    <div class="print-step"><b>02 · Download</b><p>Access the files supplied with this product through Gumroad and review the included specifications.</p></div>
    <div class="print-step"><b>03 · Print</b><p>Choose a print size that preserves the artwork's original proportions. A local print professional can help match the dimensions to the supplied file.</p></div>
  </div>
  <p class="digital-reminder"><strong>Please note:</strong> No physical artwork or frame is shipped. Available file formats, resolution, proportions, and usage terms are those stated in the product download and included license.</p>
</section>
"""

def room_showcase(page, path):
    match = re.search(r'<div class="art">.*?<img\b[^>]*\bsrc="([^"]+)"[^>]*\balt="([^"]*)"', page, flags=re.S)
    if not match:
        raise SystemExit(f"Could not locate original artwork image: {path}")
    src, alt = match.group(1), match.group(2)
    section = f"""
<section class="room-showcase" id="room-showcase">
  <div class="room-intro">
    <div class="eyebrow">Artwork presentation</div>
    <h2>Imagine it in a refined frame</h2>
    <p>A second presentation helps you picture the artwork as a framed display, while preserving its original proportions.</p>
  </div>
  <div class="artwork-display">
    <div class="artwork-frame"><img class="room-artwork" src="{src}" alt="{alt} shown in a refined frame" loading="lazy"></div>
  </div>
</section>
"""
    pattern = r'<section class="room-showcase" id="room-showcase">.*?</section>'
    if re.search(pattern, page, flags=re.S):
        return re.sub(pattern, lambda _: section.strip(), page, count=1, flags=re.S)
    marker = '<div class="purchase-strip"'
    if marker in page:
        pos = page.find(marker)
        return page[:pos] + section + "\n" + page[pos:]
    marker = '<section class="section" id="printing">'
    if marker in page:
        pos = page.find(marker)
        return page[:pos] + section + "\n" + page[pos:]
    raise SystemExit(f"Could not find insertion point for artwork display: {path}")

CATALOG = json.loads((ROOT / "catalog-data.json").read_text(encoding="utf-8"))
PRODUCT_BY_SLUG = {p.get("landing_slug"): p for p in CATALOG.get("products", []) if p.get("published")}
pages = sorted((ROOT / "landing").glob("*/index.html"))
for path in pages:
    page = path.read_text(encoding="utf-8")
    product = PRODUCT_BY_SLUG.get(path.parent.name, {})
    content_type = str(product.get("content_type", "art-decor")).strip().lower()
    is_art = content_type == "art-decor"
    is_ebook = content_type == "ebook"
    is_course = content_type == "course"
    is_lifestyle = content_type == "lifestyle"
    if content_type not in {"art-decor", "ebook", "course", "lifestyle"}:
        raise SystemExit(f"Unknown content_type for {path}: {content_type!r}")
    permalink = str(product.get("permalink", ""))
    if permalink:
        if not re.fullmatch(r"[A-Za-z0-9_-]+", permalink):
            raise SystemExit(f"Invalid product permalink for {path}: {permalink!r}")
        body_pattern = re.compile(r"<body\b([^><]*)(?:>|(?=<))", flags=re.I)
        body_matches = list(body_pattern.finditer(page))
        if len(body_matches) != 1:
            raise SystemExit(f"Expected exactly one body opening tag in {path}; found {len(body_matches)}")
        def repair_body_tag(match):
            attrs = match.group(1)
            attribute = re.compile(r"\sdata-product-permalink\s*=\s*(?:\"[^\"]*\"|'[^']*'|[^\s>]*)", flags=re.I)
            if attribute.search(attrs):
                attrs = attribute.sub(f' data-product-permalink="{permalink}"', attrs)
            else:
                attrs += f' data-product-permalink="{permalink}"'
            attrs = re.sub(r'\sdata-content-type\s*=\s*("[^"]*"|\'[^\']*\'|[^\s>]*)', "", attrs, flags=re.I)
            attrs += f' data-content-type="{content_type}"'
            return f"<body{attrs}>"
        page = body_pattern.sub(repair_body_tag, page, count=1)
    if 'id="hog-page-language"' not in page:
        selector = '<label class="language-label" for="hog-page-language">Language</label><select id="hog-page-language" aria-label="Choose language"><option value="auto">🌐 Auto</option></select>'
        page = page.replace("</header>", selector + "</header>", 1)
        page = page.replace("</style>", '.language-label{margin-left:auto;color:var(--muted);font-size:11px}#hog-page-language{max-width:190px;min-height:44px;padding:8px;background:var(--panel);color:var(--ink);border:1px solid var(--line);border-radius:4px}@media(max-width:760px){#hog-page-language{max-width:100%}}\n</style>', 1)
    if 'data-hog-summary' not in page:
        page = page.replace('<p class="desc">', '<p class="desc" data-hog-summary>', 1)
    if 'data-hog-category' not in page:
        page = page.replace('<div class="eyebrow">', '<div class="eyebrow" data-hog-category>', 1)
    if "data-hog-title" not in page:
        page = re.sub(r"<h1\b", '<h1 data-hog-title', page, count=1, flags=re.I)
    if "data-hog-subtitle" not in page:
        page = page.replace('<div class="sub"', '<div class="sub" data-hog-subtitle', 1)
    # Refresh source-owned fields from the verified catalogue while retaining
    # the existing hand-crafted page layout and curated sections.
    if product:
        page = refresh_landing_html(page, product)
    # Normalize localization markers on every run; the scheduled workflow runs repeatedly.
    page = re.sub(
        r'(<section\b[^>]*\bid="full-description")([^>]*)>',
        lambda m: m.group(1) + re.sub(r"\s+data-hog-full-description\b", "", m.group(2)) + " data-hog-full-description>",
        page,
        count=1,
    )
    page = re.sub(
        r'(<section\b[^>]*\bid="product-details")([^>]*)>',
        lambda m: m.group(1) + re.sub(r"\s+data-hog-product-details\b", "", m.group(2)) + " data-hog-product-details>",
        page,
        count=1,
    )
    # Ensure hand-crafted product pages expose the full catalogue copy to the locale switcher.
    if product and "data-hog-full-description" not in page and product.get("full_description"):
        raw = re.sub(r"^\s*Share\s*(?:\r?\n)+", "", str(product.get("full_description", "")), flags=re.I)
        paragraphs = [part.strip() for part in raw.split("\n\n") if part.strip()]
        content = "".join(f"<p>{html.escape(html.unescape(part), quote=True)}</p>" for part in paragraphs)
        section = '<section class="section" id="full-description" data-hog-full-description><div class="eyebrow">Complete artwork story</div><h2>Full product description</h2>' + content + '</section>\n'
        marker = '<section class="section" id="printing">'
        if marker in page:
            page = page.replace(marker, section + marker, 1)
        else:
            page = page.replace('<section class="closing"', section + '<section class="closing"', 1)
    # Add product-specific specifications when a custom page has no details container.
    if product and "data-hog-product-details" not in page and product.get("product_details"):
        labels = {"files_included":"Files included","product_type":"Product type","delivery":"Delivery","physical_item":"Physical item","printing":"Printing","usage":"Usage and license","bundle_item_count":"Collection contents"}
        rows = "".join(f'<p><strong>{html.escape(labels.get(k, k.replace("_", " ").title()))}:</strong> {html.escape(str(v), quote=True)}</p>' for k, v in product.get("product_details", {}).items() if v)
        section = '<section class="section" id="product-details" data-hog-product-details><div class="eyebrow">What is included</div><h2>Product specifications</h2>' + rows + '</section>\n'
        marker = '<section class="section" id="printing">'
        if marker in page:
            page = page.replace(marker, section + marker, 1)
        else:
            page = page.replace('<section class="closing"', section + '<section class="closing"', 1)
    # Repair pages produced by older enhancer versions that emitted a literal \\n.
    page = page.replace("</script>\\n</body>", "</script>\n</body>")
    locale_asset = ROOT / "assets" / "landing-i18n.js"
    locale_version = hashlib.sha256(locale_asset.read_bytes()).hexdigest()[:12]
    locale_script = f'<script src="../../assets/landing-i18n.js?v={locale_version}" defer></script>'
    if 'landing-i18n.js' not in page:
        page = page.replace("</body>", locale_script + "\n</body>", 1)
    else:
        page, replaced = re.subn(
            r'<script\b[^>]*src=["\'][^"\']*assets/landing-i18n\.js(?:\?[^"\']*)?["\'][^>]*></script>',
            locale_script,
            page,
            count=1,
            flags=re.I,
        )
        if not replaced:
            raise RuntimeError("Could not version the existing product landing localization script tag.")
    if "</style>" in page:
        if ".product-experience" not in page:
            page = page.replace("</style>", "\n/* Product-category learning and reading modules */\n.product-experience{margin:30px 0;padding:28px;border:1px solid var(--line);background:linear-gradient(135deg,#1d2422,#171b19)}\n.ebook-experience{border-color:#398d88;background:linear-gradient(135deg,#132f30,#171d1d)}\n.course-experience{border-color:#8762b5;background:linear-gradient(135deg,#2a2038,#191720)}\n.experience-points{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin-top:22px}\n.experience-points>div{padding:16px;border:1px solid #ffffff22;background:#ffffff08}\n.experience-points strong{display:block;color:#b8e8e2;font:600 15px Georgia;margin-bottom:8px}\n.course-experience .experience-points strong{color:#dfcaff}\n.experience-points p{font:14px/1.7 Arial,sans-serif!important;margin:0}\n.digital-delivery{border-left:3px solid #398d88;padding-left:22px}\n.course-experience~.digital-delivery{border-left-color:#8762b5}\n@media(max-width:760px){.product-experience{padding:18px}.experience-points{grid-template-columns:1fr}.digital-delivery{padding-left:16px}}\n" + "\n</style>", 1)
        # Replace the managed CSS block as a normalized unit. Consume its
        # preceding whitespace too, otherwise each scheduled run adds a newline.
        page = re.sub(
            r'\s*/\* Buyer clarity and print guidance \*/.*?(?=</style>)',
            '',
            page,
            count=1,
            flags=re.S,
        )
        page = page.replace("</style>", "\n" + STYLE.strip() + "\n</style>", 1)
    if is_art and 'class="purchase-strip"' not in page:
        start = page.find('<section class="hero"')
        end = page.find("</section>", start)
        if start < 0 or end < 0:
            raise SystemExit(f"Missing hero section: {path}")
        page = page[:end + len("</section>")] + "\n" + STRIP + page[end + len("</section>"):]
    if is_art and 'id="printing"' not in page:
        if '<section class="closing"' not in page:
            raise SystemExit(f"Missing closing CTA section: {path}")
        page = page.replace('<section class="closing"', DETAILS + '\n<section class="closing"', 1)
    if is_art:
        page = room_showcase(page, path)
    else:
        # Non-art products must never inherit framing, wall-display, or print-oriented modules.
        page = re.sub(r'<section class="room-showcase" id="room-showcase">.*?</section>', '', page, flags=re.S)
        page = re.sub(r'<div class="purchase-strip".*?</div>\s*</div>', '', page, flags=re.S)
        page = re.sub(r'<section class="section" id="printing">.*?</section>', '', page, flags=re.S)
        page = re.sub(r'<section class="section"><div class="eyebrow">The meaning behind the artwork</div>.*?</section>', '', page, flags=re.S)
        page = re.sub(r'<section class="section"><div class="eyebrow">Where it belongs</div>.*?</section>', '', page, flags=re.S)
        if is_ebook:
            reading_experience = """<section class="section product-experience ebook-experience" id="reading-experience">
  <div class="eyebrow">A thoughtful reading experience</div><h2>Ideas worth understanding. Knowledge worth keeping.</h2>
  <p>Explore the subject at your own pace with a digital edition designed for convenient reading and reference. Review the included formats, companion resources, and edition details before purchase.</p>
  <div class="experience-points"><div><strong>Read at your pace</strong><p>Access your digital book on compatible devices and reading applications.</p></div><div><strong>Useful beyond the page</strong><p>Use the book's ideas and included resources as a reference for further learning and reflection.</p></div><div><strong>Instant digital access</strong><p>Download the files supplied with this edition after checkout through Gumroad.</p></div></div>
</section>
"""
            digital_delivery = """<section class="section digital-delivery" id="digital-delivery"><div class="eyebrow">Your digital edition</div><h2>Purchase, download, begin reading</h2><p>After checkout, access the files included with this product through Gumroad. No physical book will be shipped. File formats, language, edition information, and usage terms are listed in the product specifications and included license.</p></section>
"""
            # The scheduled enhancer runs repeatedly. Preserve existing hand-crafted
            # modules and add only whichever required module is genuinely absent.
            if 'id="reading-experience"' not in page:
                page = page.replace('<section class="closing"', reading_experience + '<section class="closing"', 1)
            if 'id="digital-delivery"' not in page:
                page = page.replace('<section class="closing"', digital_delivery + '<section class="closing"', 1)
            page = page.replace("An original digital artwork from HALL OF GREATNESS", "A digital book from HALL OF GREATNESS")
            page = page.replace("Explore &amp; Get the Artwork ↗", "Explore the E-Book ↗")
            page = page.replace("Let your space tell a story.", "Make room for new ideas.")
            page = page.replace("Choose art that reflects what you value—and let its meaning live with you.", "Choose a subject worth exploring and begin your next reading journey.")
            page = page.replace("Get " + str(product.get("name", "")) + " ↗", "Get the e-book ↗")
        elif is_course:
            experience = """<section class="section product-experience course-experience" id="learning-experience">
  <div class="eyebrow">A guided learning experience</div><h2>Learn with direction. Put knowledge into practice.</h2>
  <p>Explore a structured educational experience designed to help you build understanding and develop practical skills. Review the course scope, learning outcomes, included materials, and access instructions before enrolling.</p>
  <div class="experience-points"><div><strong>Clear learning path</strong><p>Understand the topics and learning outcomes covered by this course.</p></div><div><strong>Learn at your pace</strong><p>Use the supplied lessons and materials according to the access terms stated for this course.</p></div><div><strong>Apply what you learn</strong><p>Connect new knowledge with practical questions, exercises, or projects where provided.</p></div></div>
</section>
<section class="section digital-delivery" id="course-access"><div class="eyebrow">Course access</div><h2>Enroll, access, make progress</h2><p>Course delivery and access instructions are provided through the product checkout and materials. Review the listed requirements, format, duration, and access terms before purchase. No physical course materials are shipped unless explicitly stated.</p></section>
"""
            # Scheduled enhancement must be idempotent: preserve any hand-crafted
            # course modules and add only the missing section independently.
            if 'id="learning-experience"' not in page:
                learning_section, access_section = experience.split(
                    '<section class="section digital-delivery" id="course-access">', 1
                )
                page = page.replace('<section class="closing"', learning_section + '<section class="closing"', 1)
            else:
                access_section = experience.split(
                    '<section class="section digital-delivery" id="course-access">', 1
                )[1]
            if 'id="course-access"' not in page:
                access_html = '<section class="section digital-delivery" id="course-access">' + access_section
                page = page.replace('<section class="closing"', access_html + '<section class="closing"', 1)
            page = page.replace("An original digital artwork from HALL OF GREATNESS", "A guided learning experience from HALL OF GREATNESS")
            page = page.replace("Explore &amp; Get the Artwork ↗", "Explore the Course ↗")
            page = page.replace("Let your space tell a story.", "Take the next step in your learning.")
            page = page.replace("Choose art that reflects what you value—and let its meaning live with you.", "Choose a learning experience that supports your goals and start building new skills.")
            page = page.replace("Get " + str(product.get("name", "")) + " ↗", "Explore the course ↗")
        elif is_lifestyle:
            experience = """<section class="section product-experience lifestyle-experience" id="lifestyle-experience">
  <div class="eyebrow">Personal style for everyday technology</div><h2>Make your everyday digital experience your own.</h2>
  <p>Explore coordinated digital accessories designed to personalize compatible devices and everyday screens. Review the included files, supported setup options, and personal-use terms before purchase.</p>
  <div class="experience-points"><div><strong>Personalize your screens</strong><p>Discover wallpapers, visual themes, and screen concepts for a coordinated look.</p></div><div><strong>Make icons your own</strong><p>Use the supplied icon artwork and setup guidance where supported by your device and launcher.</p></div><div><strong>Digital delivery</strong><p>Download the files included with your purchase through Gumroad. No physical item will be shipped.</p></div></div>
</section>
"""
            if 'id="lifestyle-experience"' not in page:
                page = page.replace('<section class="closing"', experience + '<section class="closing"', 1)
            page = page.replace("An original digital artwork from HALL OF GREATNESS", "A digital lifestyle collection from HALL OF GREATNESS")
            page = page.replace("Explore &amp; Get the Artwork ↗", "Explore the Collection ↗")
            page = page.replace("Let your space tell a story.", "Make your digital space your own.")
            page = page.replace("Choose art that reflects what you value—and let its meaning live with you.", "Choose digital details that reflect your personal style.")
            page = page.replace("Get " + str(product.get("name", "")) + " ↗", "Explore the collection ↗")
        page = page.replace("Art with a Soul. A Message Without Borders.", "Knowledge. Ideas. Discovery.")
        page = page.replace("Digital artwork · Instant download through Gumroad", "Digital product · Access through Gumroad")
        page = page.replace("Digital art", "Digital product")
    # Add consistent search/social metadata and trust links to every product landing page.
    social = """<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="HALL OF GREATNESS | Digital Art">
<meta name="twitter:description" content="Discover meaningful printable art from HALL OF GREATNESS.">
"""
    if 'name="twitter:card"' not in page:
        page = page.replace("</head>", social + "\n</head>", 1)
    if 'class="footer-links"' not in page:
        links = """<nav class="footer-links" aria-label="Information and support"><a href="../../privacy.html">Privacy</a><a href="../../terms.html">Terms</a><a href="../../contact.html">Contact</a><a href="https://alshayebemad.gumroad.com/" target="_blank" rel="noopener">Gumroad store ↗</a></nav>"""
        page = re.sub(r'(</footer>)', links + r'\n\1', page, count=1)
        page = page.replace("</style>", ".footer-links{display:flex;gap:16px;flex-wrap:wrap;align-items:center}.footer-links a{color:var(--gold);text-decoration:none;min-height:44px;display:inline-flex;align-items:center;font-size:12px}\n</style>", 1)
    if "assets/utm-attribution.js" not in page:
        page = page.replace("</body>", '<script src="../../assets/utm-attribution.js" defer></script>\n</body>', 1)
    # Two legacy artwork pages have narrow-screen intrinsic-width overflow.
    # Keep the correction scoped to those pages and preserve all content.
    if path.parent.name in {"silent-horizons", "beyond-the-universe"}:
        mobile_safety = """
/* Narrow-screen overflow correction for this legacy landing page */
@media(max-width:360px){
  .wrap,.hero,.hero>*{min-width:0;max-width:100%}
  .wrap{overflow-x:clip}
  .wrap *{overflow-wrap:anywhere}
  header>*{min-width:0;max-width:100%}
  #hog-page-language{min-width:0;max-width:100%}
}
"""
        page = page.replace("</style>", mobile_safety + "\\n</style>", 1)
    # Apply the approved GOLDEN FLOW visual system as one shared stylesheet.
    # Keep each product's unique copy, image, price, Gumroad URL and category modules intact.
    page = re.sub(r"^(?:\\n)+(?=<!doctype|<html)", "", page, flags=re.I)
    stylesheet = '<link rel="stylesheet" href="../../assets/product-landing.css?v=20261226" data-hog-unified-style>'
    if 'data-hog-unified-style' not in page:
        if page.count("</head>") != 1:
            raise SystemExit(f"Expected one </head> before applying shared design: {path}")
        page = page.replace("</head>", stylesheet + "\n</head>", 1)
    path.write_text(page, encoding="utf-8")

print(f"Updated {len(pages)} landing pages: artwork proportions, buyer guidance, SEO metadata, and trust navigation.")


# Product-level search and social metadata. Values are sourced from the verified catalogue.
import html as html_lib

catalog = json.loads((ROOT / "catalog-data.json").read_text(encoding="utf-8"))
products_by_slug = {
    str(product.get("landing_slug", "")).strip(): product
    for product in catalog.get("products", [])
    if product.get("published") and product.get("landing_slug")
}

def get_meta_value(page, attribute, key):
    pattern = re.compile(
        r'<meta\b(?=[^>]*\b' + re.escape(attribute) +
        r'\s*=\s*["\']' + re.escape(key) + r'["\'])[^>]*>',
        flags=re.I,
    )
    match = pattern.search(page)
    if not match:
        return ""
    content = re.search(r'\bcontent\s*=\s*(["\'])(.*?)\1', match.group(0), flags=re.I | re.S)
    return html_lib.unescape(content.group(2)).strip() if content else ""

def set_meta_tag(page, attribute, key, value):
    pattern = re.compile(
        r'<meta\b(?=[^>]*\b' + re.escape(attribute) +
        r'\s*=\s*["\']' + re.escape(key) + r'["\'])[^>]*>\s*',
        flags=re.I,
    )
    page = pattern.sub("", page)
    tag = f'<meta {attribute}="{html_lib.escape(key, quote=True)}" content="{html_lib.escape(value, quote=True)}">\n'
    return page.replace("</head>", tag + "</head>", 1)

for path in pages:
    page = path.read_text(encoding="utf-8")
    # Remove literal escaped newline tokens accidentally emitted before the document.
    page = re.sub(r"^(?:\\n)+", "", page)
    # Decode images asynchronously without changing their source, dimensions, or artwork.
    page = re.sub(r'<img\b(?![^>]*\bdecoding=)', '<img decoding="async"', page, flags=re.I)
    product = products_by_slug.get(path.parent.name)
    canonical_match = re.search(r'<link\b[^>]*\brel=["\']canonical["\'][^>]*\bhref=["\']([^"\']+)["\']', page, flags=re.I)
    canonical = html_lib.unescape(canonical_match.group(1)) if canonical_match else ""
    if not canonical:
        canonical = "https://hallofgreatnessart.github.io/hall-of-greatness-storefront/landing/" + path.parent.name + "/"
    if product and product.get("price_usd") is not None:
        amount = f'{float(product["price_usd"]):.2f}'
        price_container = re.compile(
            r'(<(?:div|span|p)\b[^>]*class=["\'][^"\']*\bprice\b[^"\']*["\'][^>]*>)(.*?)(</(?:div|span|p)\s*>)',
            flags=re.I | re.S,
        )
        def refresh_visible_price(match):
            inner, count = re.subn(r'\$\s*[0-9][0-9,]*(?:\.[0-9]{1,2})?', "$" + amount, match.group(2), count=1)
            return match.group(1) + inner + match.group(3) if count else match.group(0)
        page = price_container.sub(refresh_visible_price, page)
        page = set_meta_tag(page, "property", "product:price:amount", amount)
        product_parts = urlsplit(str(product.get("url", "")))
        def refresh_checkout_href(match):
            raw = html_lib.unescape(match.group(2))
            parts = urlsplit(raw)
            if (parts.scheme, parts.netloc, parts.path) != (product_parts.scheme, product_parts.netloc, product_parts.path):
                return match.group(0)
            query = parse_qsl(parts.query, keep_blank_values=True)
            if not any(key == "price" for key, _ in query):
                return match.group(0)
            query = [(key, amount if key == "price" else value) for key, value in query]
            updated = urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(query), parts.fragment))
            return match.group(1) + html_lib.escape(updated, quote=True) + match.group(3)
        page = re.sub(r'(\s+href=["\'])([^"\']+)(["\'])', refresh_checkout_href, page, flags=re.I)
        # Art & Decor landing pages lead directly to the matching Gumroad product page.
        # Keep campaign attribution on the landing-page visit, but do not add a second
        # tracking URL to the buyer's final product destination.
        if product.get("content_type") == "art-decor":
            def direct_product_url(raw):
                parts = urlsplit(raw)
                if (parts.scheme, parts.netloc, parts.path) != (product_parts.scheme, product_parts.netloc, product_parts.path):
                    return raw
                query = [(key, value) for key, value in parse_qsl(parts.query, keep_blank_values=True)
                         if not key.lower().startswith("utm_") and key.lower() != "wanted"]
                query.append(("wanted", "true"))
                return urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(query), parts.fragment))

            def mark_direct_product_link(match):
                raw = html_lib.unescape(match.group(2))
                updated = direct_product_url(raw)
                if updated == raw:
                    return match.group(0)
                tag = match.group(0)
                tag = re.sub(r'(\bhref=["\'])[^"\']+(["\'])', lambda href: href.group(1) + html_lib.escape(updated, quote=True) + href.group(2), tag, count=1, flags=re.I)
                tag = re.sub(r'\sdata-hog-direct-product\s*=\s*(["\'][^"\']*["\']|[^\s>]+)', '', tag, flags=re.I)
                return tag[:-1] + ' data-hog-direct-product="true">'

            page = re.sub(r'<a\b[^>]*\bhref=(["\'])([^"\']+)\1[^>]*>', mark_direct_product_link, page, flags=re.I)
    canonical_pattern = re.compile(
        r'<link\b(?=[^>]*\brel=["\']canonical["\'])[^>]*>\s*',
        flags=re.I,
    )
    page = canonical_pattern.sub("", page)
    canonical_tag = f'<link rel="canonical" href="{html_lib.escape(canonical, quote=True)}">\n'
    page = page.replace("</head>", canonical_tag + "</head>", 1)
    title_match = re.search(r'<title>(.*?)</title>', page, flags=re.I | re.S)
    page_title = html_lib.unescape(re.sub(r"\s+", " ", title_match.group(1))).strip() if title_match else "HALL OF GREATNESS | Digital Art"
    og_title = get_meta_value(page, "property", "og:title") or page_title
    description = get_meta_value(page, "name", "description")
    social_description = get_meta_value(page, "property", "og:description") or description
    image_url = get_meta_value(page, "property", "og:image")
    if product:
        image_url = image_url or str(product.get("cover_url", "")).strip()
        description = description or str(product.get("summary", "")).strip()
        social_description = social_description or description
    if canonical:
        page = set_meta_tag(page, "property", "og:url", canonical)
    if description:
        page = set_meta_tag(page, "name", "description", description)
        page = set_meta_tag(page, "property", "og:description", social_description or description)
    page = set_meta_tag(page, "name", "twitter:card", "summary_large_image")
    page = set_meta_tag(page, "name", "twitter:title", og_title)
    if social_description:
        page = set_meta_tag(page, "name", "twitter:description", social_description)
    if image_url:
        page = set_meta_tag(page, "name", "twitter:image", image_url)

    schema_pattern = re.compile(
        r'<script\b(?=[^>]*\bid=["\']product-jsonld["\'])[^>]*>.*?</script>\s*',
        flags=re.I | re.S,
    )
    page = schema_pattern.sub("", page)
    if product:
        schema = {
            "@context": "https://schema.org",
            "@type": "Product",
            "name": str(product.get("name", "")).strip(),
            "description": str(product.get("summary", "")).strip() or description,
            "image": [str(product.get("cover_url", "")).strip()],
            "brand": {"@type": "Brand", "name": "HALL OF GREATNESS"},
            "category": str(product.get("category", "Digital Art")),
            "offers": {
                "@type": "Offer",
                "url": direct_product_url(str(product.get("url", "")).strip()) if product.get("content_type") == "art-decor" else str(product.get("url", "")).strip(),
                "priceCurrency": "USD",
                "price": f'{float(product.get("price_usd", 0)):.2f}',
                "availability": "https://schema.org/InStock",
            },
        }
        schema_json = json.dumps(schema, ensure_ascii=False).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
        page = page.replace(
            "</head>",
            '<script type="application/ld+json" id="product-jsonld">' + schema_json + '</script>\n</head>',
            1,
        )
    path.write_text(page, encoding="utf-8")

print(f"SEO metadata and Product structured data refreshed for {len(pages)} landing pages.")
