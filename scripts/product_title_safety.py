"""Safe handling of Arabic display titles for branded product names."""

def resolve_arabic_title(source_title: str, existing_title: str):
    """Return (title, action) without overwriting a valid existing translation."""
    source_title = str(source_title or "").strip()
    existing_title = str(existing_title or "").strip()
    if existing_title:
        if "&" in source_title and "&apos;" in existing_title:
            return existing_title.replace("&apos;", "&"), "repaired"
        return existing_title, "preserved"
    if "&" in source_title:
        return source_title, "source-preserved"
    return "", "translate"
