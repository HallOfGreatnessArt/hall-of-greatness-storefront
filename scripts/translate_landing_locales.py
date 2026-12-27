#!/usr/bin/env python3
"""Create isolated, unapproved landing-page translation candidates with Argos.

This script never writes to locales/ and never edits the Arabic locale.
Generated machine translations remain hidden until a human/editorial reviewer
approves the UI and each product entry in its JSON status fields.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import time
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "landing-locales" / "languages.json"
CATALOG = ROOT / "catalog-data.json"
EBOOK_COPY = ROOT / "ebook-copy.json"
UI_SOURCE = ROOT / "assets" / "i18n.js"
OUT = ROOT / "landing-locales"

def digest(value: object) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()

def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))

def read_english_ui() -> dict[str, str]:
    match = re.search(r"const M=(\{[\s\S]*?\});\nconst map=", UI_SOURCE.read_text(encoding="utf-8"))
    if not match:
        raise SystemExit("Cannot locate canonical English UI dictionary.")
    dictionary = json.loads(match.group(1))
    return dictionary.get("en", {})

def collect_strings(value, path=()):
    if isinstance(value, str):
        yield path, value
    elif isinstance(value, dict):
        for key, child in value.items():
            yield from collect_strings(child, path + (key,))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from collect_strings(child, path + (index,))

def assign_path(target, path, value):
    current = target
    for key in path[:-1]:
        current = current[key]
    current[path[-1]] = value

def split_translation_chunks(text: str, limit: int = 420) -> list[str]:
    """Split at sentence/word boundaries while preserving every source character."""
    if len(text) <= limit:
        return [text]
    sentence_parts = re.split(r"(?<=[.!?。！？])(?=\s)|(?<=\n)", text)
    chunks: list[str] = []
    current = ""

    def add_piece(piece: str) -> None:
        nonlocal current
        if len(piece) <= limit:
            if current and len(current) + len(piece) > limit:
                chunks.append(current)
                current = ""
            current += piece
            return
        # A long sentence/paragraph is split at whitespace. A single unbroken
        # token may exceed the limit; it is kept intact rather than corrupted.
        for token in re.findall(r"\S+\s*|\s+", piece):
            if current and len(current) + len(token) > limit:
                chunks.append(current)
                current = ""
            current += token

    for part in sentence_parts:
        add_piece(part)
    if current:
        chunks.append(current)
    return chunks or [text]


def _protected_spans(text: str) -> list[tuple[int, int]]:
    """Find markup, entities, URLs, non-Latin words, and emoji without placeholders."""
    spans = [
        (match.start(), match.end())
        for match in re.finditer(
            r"<!--[\s\S]*?-->|<[^>]+>|&(?:#[0-9]+|#x[0-9A-Fa-f]+|[A-Za-z][A-Za-z0-9]+);|https?://[^\s<>]+",
            text,
        )
    ]

    # Protect non-Latin letters and their combining marks as exact source text.
    # Unicode names are used instead of a short hard-coded list of scripts.
    index = 0
    while index < len(text):
        char = text[index]
        category = unicodedata.category(char)
        name = unicodedata.name(char, "")
        is_non_latin_letter = category.startswith("L") and "LATIN" not in name
        is_symbol_or_emoji = category in {"So", "Sk"} or char in {"\u200d", "\ufe0e", "\ufe0f"}
        if is_non_latin_letter or is_symbol_or_emoji:
            begin = index
            index += 1
            while index < len(text):
                next_char = text[index]
                next_category = unicodedata.category(next_char)
                next_name = unicodedata.name(next_char, "")
                attached_mark = next_category.startswith("M")
                next_non_latin = next_category.startswith("L") and "LATIN" not in next_name
                next_symbol = next_category in {"So", "Sk"} or next_char in {"\u200d", "\ufe0e", "\ufe0f"}
                if attached_mark or next_non_latin or next_symbol:
                    index += 1
                else:
                    break
            spans.append((begin, index))
        else:
            index += 1

    if not spans:
        return []
    spans.sort()
    merged: list[list[int]] = []
    for begin, finish in spans:
        if merged and begin <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], finish)
        else:
            merged.append([begin, finish])
    return [(begin, finish) for begin, finish in merged]


def _has_latin_letters(text: str) -> bool:
    """Return whether a segment contains ordinary Latin-script prose.

    Protected non-Latin spans are reconstructed unchanged. Their adjacent
    punctuation, whitespace, or digits can therefore form standalone segments;
    those segments must not be sent to Argos as translation requests.
    """
    return any(
        unicodedata.category(char).startswith("L")
        and "LATIN" in unicodedata.name(char, "")
        for char in text
    )


def _is_unchanged_text(source: str, translated: str) -> bool:
    """Detect copy that is identical apart from whitespace/case differences."""
    normalize = lambda value: re.sub(r"\\s+", " ", value).strip().casefold()
    return normalize(source) == normalize(translated)


def _extract_latin_prose(text: str) -> str:
    """Extract only unprotected Latin-script prose from a mixed-script field.

    Non-Latin source segments (including Arabic), markup, entities, URLs, and
    emoji are preserved source content, not evidence of untranslated English.
    """
    spans = _protected_spans(text)
    if not spans:
        return text if _has_latin_letters(text) else ""
    parts: list[str] = []
    cursor = 0
    for begin, finish in spans:
        if begin > cursor:
            segment = text[cursor:begin]
            if _has_latin_letters(segment):
                parts.append(segment)
        cursor = finish
    if cursor < len(text):
        segment = text[cursor:]
        if _has_latin_letters(segment):
            parts.append(segment)
    return "".join(parts)


def _has_untranslated_latin_prose(source: str, translated: str) -> bool:
    """Reject unchanged English prose without penalizing preserved Arabic."""
    source_latin = _extract_latin_prose(source)
    if not source_latin.strip():
        return False
    translated_latin = _extract_latin_prose(translated)
    return _is_unchanged_text(source_latin, translated_latin)


def translate_long_text(text: str, translator, language_code: str) -> str:
    """Translate only ordinary text segments; never send protected source to Argos."""
    if not text.strip():
        return text

    def translate_segment(segment: str) -> str:
        # Do not call Argos for whitespace, punctuation, digits, or isolated
        # non-Latin fragments. They are source content, not translatable prose.
        if not _has_latin_letters(segment):
            return segment
        output: list[str] = []
        for chunk in split_translation_chunks(segment):
            if not chunk.strip() or not _has_latin_letters(chunk):
                output.append(chunk)
                continue
            translated = None
            last_error = None
            for attempt in range(3):
                try:
                    translated = translator.translate(chunk)
                    if isinstance(translated, str) and translated.strip():
                        break
                    last_error = ValueError("Argos returned an empty translation")
                except Exception as exc:
                    last_error = exc
                if attempt < 2:
                    time.sleep(2 ** attempt)
            if not isinstance(translated, str) or not translated.strip():
                raise ValueError(
                    f"Unsafe/empty translation for {language_code} after 3 attempts: "
                    f"{chunk[:70]!r}; {last_error}"
                )
            output.append(translated)
        return "".join(output)

    spans = _protected_spans(text)
    if not spans:
        return translate_segment(text)

    output: list[str] = []
    cursor = 0
    for begin, finish in spans:
        if begin > cursor:
            output.append(translate_segment(text[cursor:begin]))
        # Protected content is appended byte-for-byte/codepoint-for-codepoint;
        # it is never submitted to the translation engine.
        output.append(text[begin:finish])
        cursor = finish
    if cursor < len(text):
        output.append(translate_segment(text[cursor:]))
    result = "".join(output)
    if result == "":
        raise ValueError(f"Empty reconstructed translation for {language_code}.")
    return result

def translate_tree(value, translate):
    result = json.loads(json.dumps(value, ensure_ascii=False))
    for path, source in collect_strings(value):
        assign_path(result, path, translate(source))
    return result

def safe_text(value, minimum=2):
    return (
        isinstance(value, str)
        and minimum <= len(value.strip()) <= 12000
        and "\ufffd" not in value
        and not re.search(r"(.)\1{5,}", value, re.I)
        and not re.search(
            r"add to wishlist|powered by gumroad|more from this creator|"
            r"explore our collection|translation missing|lorem ipsum",
            value, re.I
        )
    )

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--language", required=True, help="Exact landing locale code, e.g. es or pt-BR")
    args = parser.parse_args()
    code = args.language
    registry = load_json(REGISTRY)
    language = next((x for x in registry["languages"] if x.get("code") == code), None)
    if not language or code == "en" or code == "ar":
        raise SystemExit("Choose a registered non-English language other than Arabic.")
    catalog = load_json(CATALOG)
    ebook_copy = load_json(EBOOK_COPY)
    english_ui = read_english_ui()
    required_ui = {key: value for key, value in english_ui.items() if key.startswith("landing")}
    if not required_ui:
        raise SystemExit("No canonical landing UI strings found.")

    # Argos language codes must match an actual en -> target package. In
    # particular, pt-BR is NOT silently mapped to generic Portuguese.
    import argostranslate.package
    import argostranslate.translate

    print("Refreshing Argos Translate's free model index...", flush=True)
    argostranslate.package.update_package_index()
    packages = argostranslate.package.get_available_packages()
    package = next((p for p in packages if p.from_code == "en" and p.to_code == code), None)
    if package is None:
        raise SystemExit(
            f"No exact free Argos model en -> {code}. No candidate was written; "
            "the language remains English-only until a suitable model is available."
        )
    installed = {x.code for x in argostranslate.translate.get_installed_languages()}
    if code not in installed:
        print(f"Installing open-source Argos model en -> {code}...", flush=True)
        argostranslate.package.install_from_path(package.download())
    installed_languages = argostranslate.translate.get_installed_languages()
    source_language = next((x for x in installed_languages if x.code == "en"), None)
    target_language = next((x for x in installed_languages if x.code == code), None)
    if not source_language or not target_language:
        raise SystemExit(f"Argos model en -> {code} installed incompletely.")
    translator = source_language.get_translation(target_language)
    if translator is None:
        raise SystemExit(f"Argos cannot initialize en -> {code}.")

    cache = {}
    def translate(text):
        if text not in cache:
            cache[text] = translate_long_text(text, translator, code)
        result = cache[text]
        if not safe_text(result, 1):
            raise ValueError(f"Unsafe/empty translation returned for {text[:70]!r}")
        return result

    print(f"Translating {len(required_ui)} landing UI strings into {code}...", flush=True)
    # Argos may leave very short, all-caps UI labels unchanged. Keep narrowly
    # scoped, explicit fallbacks for verified labels rather than accepting
    # English text as if it were translated.
    ui_overrides = {
        "es": {"landingReaderValue": "VALOR PARA EL LECTOR", "landingEdition": "EDICIÓN Y ENTREGA"},
        "hi": {"landingReaderValue": "पाठक के लिए मूल्य"},
        "id": {
            "landingDetails": "DETAIL PRODUK",
            "landingSecureCheckout": "Pembayaran aman melalui Gumroad",
        },
        "sv": {
            "landingDetailPrinting": "Utskrift",
            "landingMetaFormat": "Format",
            "landingReaderValue": "LÄSVÄRDE",
            "landingAudience": "AVSEDDA LÄSARE",
        },
        "tr": {
            "landingBuy": "Satın al / indir",
            "landingEditionHeading": "Baskı bilgileri",
            "landingPackageHeading": "İçeriğe neler dahil",
            "landingDetailStructure": "Kitap yapısı",
        },
    }
    locale_overrides = ui_overrides.get(code, {})
    ui = {key: locale_overrides.get(key) or translate(value) for key, value in required_ui.items()}
    # A few short international cognates are legitimately identical across
    # languages; exempt only those verified labels from the unchanged-text gate.
    accepted_cognates = {
        "de": {"landingMetaFormat"},
        "fr": {"landingMetaFormat", "landingMetaStructure"},
        "id": {"landingMetaFormat"},
        "sv": {"landingMetaFormat"},
    }.get(code, set())
    bad_ui = [
        key for key, value in ui.items()
        if value.strip() == required_ui[key].strip() and key not in accepted_cognates
    ]
    if bad_ui:
        raise SystemExit(f"Untranslated UI strings detected: {bad_ui[:8]}")

    products = {}
    ebooks = {}
    product_errors = []
    published = [p for p in catalog.get("products", []) if p.get("published") is True]
    for index, product in enumerate(published, 1):
        permalink = product.get("permalink")
        if not permalink:
            continue
        aliases = [permalink, *(product.get("permalink_aliases") or [])]
        ebook_key = next((key for key in aliases if key in ebook_copy), None) if product.get("content_type") == "ebook" else None
        if ebook_key:
            source_ebook = ebook_copy[ebook_key].get("en") or {}
            try:
                translated_ebook = translate_tree(source_ebook, translate)
                translated_ebook["_source_hash"] = digest(source_ebook)
                translated_ebook["_translation_status"] = "machine-generated-unreviewed"
                ebooks[ebook_key] = translated_ebook
                print(f"[{index}/{len(published)}] {permalink}: ebook candidate", flush=True)
            except Exception as exc:
                product_errors.append({"product": permalink, "section": "ebook", "reason": str(exc)[:500]})
                print(f"[{index}/{len(published)}] {permalink}: ebook skipped; {exc}", flush=True)
            continue

        fields = {key: product.get(key) for key in ("summary", "full_description", "category") if product.get(key)}
        fields["product_details"] = product.get("product_details") or {}
        try:
            translated_fields = translate_tree(fields, translate)
            translated_fields["title"] = product.get("name") or permalink  # Preserve official product title verbatim
            translated_fields["_source_hash"] = digest(fields)
            translated_fields["_translation_status"] = "machine-generated-unreviewed"
            if not safe_text(translated_fields.get("summary"), 20) or not safe_text(translated_fields.get("full_description"), 40):
                raise ValueError("Translated product copy failed minimum completeness checks.")
            passthrough_fields = []
            for prose_field in ("summary", "full_description"):
                source_copy = fields.get(prose_field)
                translated_copy = translated_fields.get(prose_field)
                if not source_copy:
                    continue
                source_text = str(source_copy)
                translated_text = str(translated_copy or "")
                if _has_untranslated_latin_prose(source_text, translated_text):
                    raise ValueError(
                        f"{prose_field} retained unchanged English prose."
                    )
                if not _extract_latin_prose(source_text).strip() and _protected_spans(source_text):
                    # This field is authored in a protected non-Latin script
                    # (for example Arabic). Preserve it and disclose the
                    # source-language passthrough instead of rejecting it as
                    # untranslated English.
                    passthrough_fields.append(prose_field)
            if passthrough_fields:
                translated_fields["_source_language_passthrough_fields"] = passthrough_fields
            products[permalink] = translated_fields
            print(f"[{index}/{len(published)}] {permalink}: product candidate", flush=True)
        except Exception as exc:
            product_errors.append({"product": permalink, "section": "product", "reason": str(exc)[:500]})
            print(f"[{index}/{len(published)}] {permalink}: product skipped; {exc}", flush=True)

    candidate = {
        "_locale_code": code,
        "_translation_engine": "Argos Translate (open-source, offline model)",
        "_translation_status": "machine-generated-unreviewed",
        "_ui_reviewed": False,
        "_ui_translation_status": "machine-generated-unreviewed",
        "_ui_source_hash": digest(required_ui),
        "ui": ui,
        "products": products,
        "ebooks": ebooks,
        "_partial_product_errors": product_errors,
        "_batch_status": "partial" if product_errors else "complete",
    }
    # Final structural QA before writing the candidate file.
    if set(ui) != set(required_ui):
        raise SystemExit("Landing UI candidate is incomplete.")
    for key, item in products.items():
        source_product = next(p for p in published if p.get("permalink") == key)
        source_fields = {field: source_product.get(field) for field in ("summary", "full_description", "category") if source_product.get(field)}
        source_fields["product_details"] = source_product.get("product_details") or {}
        if item.get("_source_hash") != digest(source_fields):
            raise SystemExit(f"{code}/{key}: source hash mismatch.")
    out_path = OUT / f"{code}.json"
    out_path.write_text(json.dumps(candidate, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        f"Candidate saved: {out_path.relative_to(ROOT)}; "
        f"{len(products)} artwork/product entries, {len(ebooks)} ebook entries, "
        f"{len(product_errors)} isolated product/ebook failures. "
        "NOT buyer-visible: editorial approval is still required."
    )

if __name__ == "__main__":
    main()
