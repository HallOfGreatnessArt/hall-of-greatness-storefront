"""Quality checks for Arabic display titles without overwriting sound translations."""
import html
import re


def _looks_malformed(value: str) -> bool:
    value = str(value or "").strip()
    if not value:
        return False
    # Literal HTML entities, replacement glyphs, control chars, and broken markup
    # are strong corruption signals rather than valid localized copy.
    if re.search(r"&(?:quot|apos|amp|lt|gt);|<[^>]+>|[\ufffd\u0000-\u0008\u000b\u000c\u000e-\u001f]", value, re.I):
        return True
    if value.count('"') % 2 or value.count("(") != value.count(")"):
        return True
    return False


def _has_arabic(value: str) -> bool:
    return bool(re.search(r"[\u0600-\u06ff]", value))


def _is_suspicious_english_fallback(source_title: str, existing_title: str) -> bool:
    # Keep short brand names and acronyms (e.g. AURELLE, AI) intact, but flag
    # long untranslated English titles in a field explicitly intended for Arabic.
    words = re.findall(r"[A-Za-z]+", existing_title)
    if len(words) < 3 or _has_arabic(existing_title):
        return False
    source_words = re.findall(r"[A-Za-z]+", source_title)
    if len(source_words) < 3:
        return False
    normalize = lambda items: {word.casefold() for word in items}
    overlap = len(normalize(words) & normalize(source_words))
    return overlap / max(1, len(normalize(words) | normalize(source_words))) >= 0.8


def resolve_arabic_title(source_title: str, existing_title: str):
    """Return (title, action); preserve only a plausibly valid existing translation."""
    source_title = str(source_title or "").strip()
    existing_title = str(existing_title or "").strip()
    if existing_title:
        # A single known legacy apostrophe entity can be repaired deterministically.
        if "&" in source_title and "&apos;" in existing_title and not re.search(r"&(?:quot|amp|lt|gt);", existing_title, re.I):
            return html.unescape(existing_title), "repaired"
        if _looks_malformed(existing_title) or _is_suspicious_english_fallback(source_title, existing_title):
            return "", "translate"
        return existing_title, "preserved"
    if "&" in source_title:
        return source_title, "source-preserved"
    return "", "translate"
