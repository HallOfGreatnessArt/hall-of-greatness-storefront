"""Canonical English product copy shared by translation and landing-page builds.

Gumroad remains the source of truth. This module only removes clearly labelled
non-English appendices that creators may include in the Gumroad description,
so they are not translated a second time as if they were English source copy.
"""
from __future__ import annotations

import re


def canonical_english_description(value: object) -> str:
    text = str(value or "").strip()
    # Only strip this known multilingual appendix when all three markers are
    # present. This avoids deleting ordinary product copy that mentions one
    # language name or a foreign-language title.
    markers = ("DEUTSCH", "हिन्दी", "বাংলা")
    if not all(re.search(rf"(?m)^\s*{re.escape(marker)}\s*$", text) for marker in markers):
        return text
    text = re.sub(
        r"(?ims)^\s*DEUTSCH\s*$.*?(?=^\s*EXPLORE EACH BOOK INDIVIDUALLY\s*$|\Z)",
        "",
        text,
    )
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def landing_translation_fields(product: dict) -> dict:
    fields = {
        key: product.get(key)
        for key in ("summary", "full_description", "category")
        if product.get(key)
    }
    if "full_description" in fields and "THE AI AGE" in str(product.get("name", "")).upper():
        fields["full_description"] = canonical_english_description(fields["full_description"])
    fields["product_details"] = product.get("product_details") or {}
    return fields
