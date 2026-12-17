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
    description = str(product.get("full_description") or "").strip()
    if len(re.sub(r"\\W", "", description)) < 35 or description.strip() in {".", "-", "—"}:
        description = ""
    cover = str(product.get("cover_url") or "").strip()
    checkout = str(product.get("url") or "").strip()

    if name:
        page = _replace_inner(
            page,
            r'(<h1\b[^>]*\bdata-hog-title\b[^>]*>)(.*?)(</h1\s*>)',
            _escaped(name),
        )
        page_title = name + " | HALL OF GREATNESS"
        if len(page_title) > 60:
            page_title = name
        page = re.sub(
            r'<title>.*?</title>',
            '<title>' + _escaped(page_title) + '</title>',
            page, count=1, flags=re.I | re.S,
        )
        page = re.sub(
            r'(<meta\b(?=[^>]*\bproperty=["\']og:title["\'])[^>]*\bcontent=["\'])(.*?)(["\'][^>]*>)',
            lambda m: m.group(1) + _escaped(name + " | HALL OF GREATNESS") + m.group(3),
            page, count=1, flags=re.I | re.S,
        )

    valid_summary = len(re.sub(r"\W", "", summary)) >= 10 and summary.strip() not in {".", "-", "—"}
    if valid_summary:
        page = _replace_inner(
            page,
            r'(<p\b[^>]*\bdata-hog-summary\b[^>]*>)(.*?)(</p\s*>)',
            _escaped(summary),
        )
        # Search description is validated at 70–160 characters by the site QA.
        if len(summary) >= 70:
            meta_summary = summary if len(summary) <= 157 else summary[:154].rsplit(" ", 1)[0].rstrip(" ,;:") + "..."
            pattern = r'(<meta\b(?=[^>]*\bname=["\']description["\'])[^>]*\bcontent=["\'])(.*?)(["\'][^>]*>)'
            page = re.sub(pattern, lambda m: m.group(1) + _escaped(meta_summary) + m.group(3), page, count=1, flags=re.I | re.S)
        social_summary = summary if len(summary) <= 250 else summary[:247].rsplit(" ", 1)[0].rstrip(" ,;:") + "..."
        pattern = r'(<meta\b(?=[^>]*\bproperty=["\']og:description["\'])[^>]*\bcontent=["\'])(.*?)(["\'][^>]*>)'
        page = re.sub(pattern, lambda m: m.group(1) + _escaped(social_summary) + m.group(3), page, count=1, flags=re.I | re.S)


    if cover:
        # Update the hero cover and dedicated room-artwork image, not mockups.
        seen_first = False
        def update_image(match):
            nonlocal seen_first
            tag = match.group(0)
            is_first = not seen_first
            seen_first = True
            is_room_art = bool(re.search(r'\bclass=["\'][^"\']*\broom-artwork\b', tag, flags=re.I))
            if not (is_first or is_room_art):
                return tag
            if re.search(r'\bsrc=["\']', tag, flags=re.I):
                tag = re.sub(r'\bsrc=(["\']).*?\1', 'src="' + _escaped(cover) + '"', tag, count=1, flags=re.I | re.S)
            else:
                tag = tag[:-1] + ' src="' + _escaped(cover) + '">'
            if re.search(r'\balt=["\']', tag, flags=re.I):
                tag = re.sub(r'\balt=(["\']).*?\1', 'alt="' + _escaped(name or "Digital artwork") + '"', tag, count=1, flags=re.I | re.S)
            else:
                tag = tag[:-1] + ' alt="' + _escaped(name or "Digital artwork") + '">'
            return tag
        page = re.sub(r'<img\b[^>]*>', update_image, page, flags=re.I | re.S)
        page = re.sub(
            r'(<meta\b(?=[^>]*\bproperty=["\']og:image["\'])[^>]*\bcontent=["\'])(.*?)(["\'][^>]*>)',
            lambda m: m.group(1) + _escaped(cover) + m.group(3),
            page, count=1, flags=re.I | re.S,
        )

    if checkout:
        parts = urlsplit(checkout)
        if parts.scheme == "https" and parts.hostname and (parts.hostname == "gumroad.com" or parts.hostname.endswith(".gumroad.com")):
            # Only purchase CTA buttons are source-owned; related-product links stay intact.
            def replace_checkout(match):
                return match.group(1) + _escaped(checkout) + match.group(3)
            page = re.sub(r'(<a\b(?=[^>]*\bclass=["\'][^"\']*\bbtn\b)[^>]*\bhref=["\'])([^"\']+)(["\'])', replace_checkout, page, flags=re.I)

    if product.get("price_usd") is not None:
        amount = f'${float(product["price_usd"]):,.2f}'
        page = re.sub(
            r'(<(?:div|span|p)\b[^>]*\bclass=["\'][^"\']*\bprice\b[^"\']*["\'][^>]*>)(.*?)(</(?:div|span|p)\s*>)',
            lambda m: m.group(1) + re.sub(r'\$\s*[0-9][0-9,]*(?:\.[0-9]{1,2})?', amount, m.group(2), count=1) + m.group(3),
            page, count=1, flags=re.I | re.S,
        )
        page = re.sub(
            r'(<meta\b(?=[^>]*\bproperty=["\']product:price:amount["\'])[^>]*\bcontent=["\'])(.*?)(["\'][^>]*>)',
            lambda m: m.group(1) + f'{float(product["price_usd"]):.2f}' + m.group(3),
            page, count=1, flags=re.I | re.S,
        )
    schema = re.search(r'(<script\b[^>]*\bid=["\']product-jsonld["\'][^>]*>)(.*?)(</script\s*>)', page, flags=re.I | re.S)
    if schema:
        import json
        try:
            data = json.loads(schema.group(2))
            data["name"] = name or data.get("name", "")
            data["description"] = summary if len(re.sub(r"\\W", "", summary)) >= 35 and summary.strip() not in {".", "-", "—"} else data.get("description", "")
            if cover:
                data["image"] = [cover]
            if checkout:
                data.setdefault("offers", {})["url"] = checkout
            if product.get("price_usd") is not None:
                data.setdefault("offers", {})["price"] = f'{float(product["price_usd"]):.2f}'
            updated_schema = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
            page = page[:schema.start()] + schema.group(1) + updated_schema + schema.group(3) + page[schema.end():]
        except (ValueError, TypeError):
            pass

    if description:
        # If an existing hand-crafted page has no full-description module,
        # insert the official description before its closing purchase section.
        if not re.search(r'<section\b[^>]*\bid=["\']full-description["\']', page, flags=re.I):
            paragraphs = "".join("<p>" + _escaped(part.strip()) + "</p>" for part in description.split("\n\n") if part.strip())
            section_html = '<section class="section" id="full-description" data-hog-full-description><div class="eyebrow">Complete product description</div><h2>Full product description</h2>' + paragraphs + '</section>\n'
            if '<section class="closing"' in page:
                page = page.replace('<section class="closing"', section_html + '<section class="closing"', 1)
            elif "</main>" in page:
                page = page.replace("</main>", section_html + "</main>", 1)
        section = re.search(r'(<section\b[^>]*\bid=["\']full-description["\'][^>]*>)(.*?)(</section\s*>)', page, flags=re.I | re.S)
        if section:
            body = section.group(2)
            heading = re.search(r'<h2\b[^>]*>.*?</h2\s*>', body, flags=re.I | re.S)
            heading_end = heading.end() if heading else 0
            paragraphs = "".join("<p>" + _escaped(part.strip()) + "</p>" for part in description.split("\n\n") if part.strip())
            body = body[:heading_end] + paragraphs
            page = page[:section.start()] + section.group(1) + body + section.group(3) + page[section.end():]


    # Gumroad additional details are source-owned product information. Refresh
    # their visible section without changing its curated heading or page layout.
    if isinstance(product.get("product_details"), dict):
        details = product["product_details"]
        labels = {
            "files_included": "Files included",
            "product_type": "Product type",
            "product_format": "Product format",
            "delivery": "Delivery",
            "physical_item": "Physical item",
            "printing": "Printing",
            "usage": "Usage and license",
            "bundle_item_count": "Collection contents",
        }
        rows = "".join(
            "<p><strong>" + _escaped(labels.get(key, key.replace("_", " ").title())) +
            ":</strong> " + _escaped(value) + "</p>"
            for key, value in details.items() if str(value or "").strip()
        )
        section = re.search(
            r"(<section\b[^>]*\bid=\"product-details\"[^>]*>)(.*?)(</section\s*>)",
            page, flags=re.I | re.S,
        )
        if rows:
            if section:
                body = section.group(2)
                heading = re.search(r'<h2\b[^>]*>.*?</h2\s*>', body, flags=re.I | re.S)
                heading_end = heading.end() if heading else 0
                body = body[:heading_end] + rows
                opening = section.group(1)
                if not re.search(r'\bdata-hog-product-details\b', opening, flags=re.I):
                    opening = opening[:-1] + ' data-hog-product-details>'
                page = page[:section.start()] + opening + body + section.group(3) + page[section.end():]
            else:
                section_html = (
                    '<section class="section" id="product-details" data-hog-product-details>'
                    '<div class="eyebrow">Product information</div><h2>Product details</h2>' +
                    rows + '</section>\n'
                )
                marker = '<section class="section" id="printing"'
                if marker in page:
                    page = page.replace(marker, section_html + marker, 1)
                elif '<section class="closing"' in page:
                    page = page.replace('<section class="closing"', section_html + '<section class="closing"', 1)
                elif "</main>" in page:
                    page = page.replace("</main>", section_html + "</main>", 1)
        elif section:
            page = page[:section.start()] + page[section.end():]


    # Course 01 is a standalone EPUB, not the five-book bundle. Remove only
    # the legacy buyer notice on this exact Gumroad product; leave all other
    # curated sections and product pages untouched.
    if str(product.get("permalink") or "").strip() == "AIMASTERYACADEMYCourse01":
        def remove_course_01_bundle_notice(match):
            section = match.group(0)
            if (
                re.search(r'<div\b[^>]*class=["\'][^"\']*eyebrow[^"\']*["\'][^>]*>\s*Before you purchase\s*</div>', section, flags=re.I | re.S)
                and re.search(r'This is a digital book bundle\..*?five books', section, flags=re.I | re.S)
            ):
                return ""
            return section

        # Inspect each section independently so the match can never consume
        # the hero/title or any preceding curated content.
        page = re.sub(
            r'<section\b[^>]*>.*?</section\s*>',
            remove_course_01_bundle_notice,
            page,
            count=0,
            flags=re.I | re.S,
        )


    return page
