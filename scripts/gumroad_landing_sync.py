"""Apply verified Gumroad catalogue fields to an existing product landing page."""
from __future__ import annotations

import html
import re
from urllib.parse import urlsplit


def _escaped(value: object) -> str:
    return html.escape(str(value or ""), quote=True)


def _replace_inner(page: str, pattern: str, value: str) -> str:
    return re.sub(pattern, lambda m: m.group(1) + value + m.group(3), page, count=1, flags=re.I | re.S)


def refresh_landing_html(page: str, product: dict) -> str:
    """Refresh only source-owned visible fields; preserve page design and curated modules."""
    name = str(product.get("name") or "").strip()
    summary = str(product.get("summary") or "").strip()
    description = str(product.get("full_description") or summary).strip()
    cover = str(product.get("cover_url") or "").strip()
    checkout = str(product.get("url") or "").strip()

    if name:
        page = _replace_inner(
            page,
            r'(<h1\b[^>]*\bdata-hog-title\b[^>]*>)(.*?)(</h1\s*>)',
            _escaped(name),
        )
        page = re.sub(
            r'<title>.*?</title>',
            '<title>' + _escaped(name) + ' | HALL OF GREATNESS</title>',
            page, count=1, flags=re.I | re.S,
        )
        page = re.sub(
            r'(<meta\b(?=[^>]*\bproperty=["\']og:title["\'])[^>]*\bcontent=["\'])(.*?)(["\'][^>]*>)',
            lambda m: m.group(1) + _escaped(name + " | HALL OF GREATNESS") + m.group(3),
            page, count=1, flags=re.I | re.S,
        )

    if summary:
        page = _replace_inner(
            page,
            r'(<p\b[^>]*\bdata-hog-summary\b[^>]*>)(.*?)(</p\s*>)',
            _escaped(summary),
        )
        for attr in ("name", "property"):
            key = "description" if attr == "name" else "og:description"
            pattern = r'(<meta\b(?=[^>]*\b' + attr + r'=["\']' + re.escape(key) + r'["\'])[^>]*\bcontent=["\'])(.*?)(["\'][^>]*>)'
            page = re.sub(pattern, lambda m: m.group(1) + _escaped(summary[:250]) + m.group(3), page, count=1, flags=re.I | re.S)

    if cover:
        # The first artwork image is the canonical product cover. Keep all room/mockup
        # assets untouched; update only the hero cover and explicitly marked copies.
        img_pattern = r'<img\b[^>]*>'
        images = list(re.finditer(img_pattern, page, flags=re.I | re.S))
        for index, match in enumerate(images):
            tag = match.group(0)
            if index == 0 or re.search(r'\bclass=["\'][^"\']*room-artwork', tag, flags=re.I):
                if re.search(r'\bsrc=["\']', tag, flags=re.I):
                    tag = re.sub(r'\bsrc=(["\']).*?\1', 'src="' + _escaped(cover) + '"', tag, count=1, flags=re.I | re.S)
                else:
                    tag = tag[:-1] + ' src="' + _escaped(cover) + '">'
                if 'data-hog-cover' not in tag:
                    tag = tag[:-1] + ' data-hog-cover>'
                page = page[:match.start()] + tag + page[match.end():]
                # Recompute later offsets after the first replacement.
                break

        page = re.sub(
            r'(<meta\b(?=[^>]*\bproperty=["\']og:image["\'])[^>]*\bcontent=["\'])(.*?)(["\'][^>]*>)',
            lambda m: m.group(1) + _escaped(cover) + m.group(3),
            page, count=1, flags=re.I | re.S,
        )

    if checkout:
        parts = urlsplit(checkout)
        if parts.scheme == "https" and parts.hostname and (parts.hostname == "gumroad.com" or parts.hostname.endswith(".gumroad.com")):
            def replace_checkout(match):
                raw = html.unescape(match.group(2))
                old = urlsplit(raw)
                if old.scheme == "https" and old.hostname and (old.hostname == "gumroad.com" or old.hostname.endswith(".gumroad.com")) and "/l/" in old.path:
                    return match.group(1) + _escaped(checkout) + match.group(3)
                return match.group(0)
            page = re.sub(r'(\bhref=["\'])([^"\']+)(["\'])', replace_checkout, page, flags=re.I)

    if description:
        # If an existing hand-crafted page has no full-description module,
        # insert the official description before its closing purchase section.
        if not re.search(r'<section\\b[^>]*\\bid=["\\']full-description["\\']', page, flags=re.I):
            paragraphs = "".join("<p>" + _escaped(part.strip()) + "</p>" for part in re.split(r"\\n{2,}", description) if part.strip())
            section_html = '<section class="section" id="full-description" data-hog-full-description><div class="eyebrow">Complete product description</div><h2>Full product description</h2>' + paragraphs + '</section>\\n'
            if '<section class="closing"' in page:
                page = page.replace('<section class="closing"', section_html + '<section class="closing"', 1)
            elif "</main>" in page:
                page = page.replace("</main>", section_html + "</main>", 1)
        section = re.search(r'(<section\b[^>]*\bid=["\']full-description["\'][^>]*>)(.*?)(</section\s*>)', page, flags=re.I | re.S)
        if section:
            body = section.group(2)
            heading = re.search(r'<h2\b[^>]*>.*?</h2\s*>', body, flags=re.I | re.S)
            heading_end = heading.end() if heading else 0
            paragraphs = "".join("<p>" + _escaped(part.strip()) + "</p>" for part in re.split(r"\n{2,}", description) if part.strip())
            body = body[:heading_end] + paragraphs
            page = page[:section.start()] + section.group(1) + body + section.group(3) + page[section.end():]

    return page
