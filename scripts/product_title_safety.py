"""Safe handling of Arabic display titles for branded product names."""
import re


HTML_ENTITY = re.compile(r"&(?:apos|amp|lt|gt|quot);", re.IGNORECASE)


def resolve_arabic_title(source_title: str, existing_title: str):
    """Return (title, action), preserving good translations and rejecting encoded corruption."""
    source_title = str(source_title or "").strip()
    existing_title = str(existing_title or "").strip()
    if existing_title:
        # Translation engines sometimes leak HTML entities into buyer-facing titles.
        # These are not valid editorial translations: fall back to the exact source title.
        if HTML_ENTITY.search(existing_title):
            return source_title, "repaired"
        return existing_title, "preserved"
    if "&" in source_title:
        return source_title, "source-preserved"
    return "", "translate"
