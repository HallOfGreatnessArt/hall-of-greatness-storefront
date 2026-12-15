#!/usr/bin/env python3
"""Read-only quality checks for storefront locale files and product translations."""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
registry = json.loads((ROOT / "locales/languages.json").read_text(encoding="utf-8"))
source = (ROOT / "assets/i18n.js").read_text(encoding="utf-8")
landing_source = (ROOT / "assets/landing-i18n.js").read_text(encoding="utf-8")
match = re.search(r"const M=(\{[\s\S]*?\})\s*;?\s*const map=", source)
if not match:
    raise SystemExit("ERROR: canonical UI dictionary not found in assets/i18n.js")
canonical = json.loads(match.group(1))
english = canonical.get("en", {})
expected_keys = set(english)
catalog = json.loads((ROOT / "catalog-data.json").read_text(encoding="utf-8"))
ebook_copy = json.loads((ROOT / "ebook-copy.json").read_text(encoding="utf-8"))
published = [p for p in catalog.get("products", []) if p.get("published")]
expected_products = {p.get("permalink") for p in published if p.get("permalink")}
source_products = {p.get("permalink"): p for p in published if p.get("permalink")}

errors = []
warnings = []
counts = {"registered": 0, "files": 0, "reviewed": 0, "machine": 0, "unmarked": 0}
rtl_missing = []

for entry in registry.get("languages", []):
    code = entry.get("code")
    if not code:
        errors.append("Language registry contains an entry without a code")
        continue
    if code == "en":
        continue
    counts["registered"] += 1
    path = ROOT / "locales" / (code + ".json")
    if not path.exists():
        warnings.append(f"MISSING LOCALE FILE: {code} ({path.relative_to(ROOT)})")
        if entry.get("rtl"):
            rtl_missing.append(code)
        continue
    counts["files"] += 1
    try:
        raw = path.read_text(encoding="utf-8")
        data = json.loads(raw)
    except (UnicodeError, json.JSONDecodeError) as exc:
        errors.append(f"INVALID LOCALE {code}: {exc}")
        continue
    ui = data.get("ui")
    if not isinstance(ui, dict):
        errors.append(f"{code}: missing or invalid ui dictionary")
        ui = {}
    missing = sorted(expected_keys - set(ui))
    extra = sorted(set(ui) - expected_keys)
    empty = sorted(k for k, v in ui.items() if not isinstance(v, str) or not v.strip())
    if missing:
        message=f"{code}: {len(missing)} missing UI keys: {', '.join(missing[:8])}"
        warnings.append(message + " (only product pages with complete UI and content may offer this locale)")
    if extra:
        errors.append(f"{code}: {len(extra)} unexpected UI keys: {', '.join(extra[:8])}")
    if empty:
        message=f"{code}: {len(empty)} empty/non-string UI values: {', '.join(empty[:8])}"
        warnings.append(message + " (affected product pages must omit this locale)")
    unchanged = [k for k in expected_keys if ui.get(k) == english.get(k)]
    if unchanged:
        warnings.append(f"{code}: {len(unchanged)} UI values exactly match English (possible untranslated copy)")
    status = data.get("_ui_translation_status", "unmarked")
    if data.get("_ui_reviewed") is True and status == "editorially-reviewed":
        counts["reviewed"] += 1
    elif status == "machine-generated-unreviewed":
        counts["machine"] += 1
    else:
        counts["unmarked"] += 1

    # Gallery availability is a separate public-catalogue setting. Product-page
    # readiness is evaluated independently for each product below and by builders.
    products = data.get("products", {})
    ebooks = data.get("ebooks", {})
    missing_ebooks = sorted(set(ebook_copy) - set(ebooks))
    if missing_ebooks:
        warnings.append(f"{code}: {len(missing_ebooks)} curated e-book translations missing; those individual books must not offer this locale: {', '.join(missing_ebooks[:6])}")
    for book_key, source_copy in ebook_copy.items():
        translated = ebooks.get(book_key, {})
        if not isinstance(translated, dict):
            warnings.append(f"{code}/{book_key}: curated e-book translation is missing or malformed; this book must omit the locale")
            continue
        expected_hash = __import__("hashlib").sha256(json.dumps(source_copy.get("en", {}), ensure_ascii=False, sort_keys=True).encode()).hexdigest()
        if translated.get("_source_hash") != expected_hash:
            warnings.append(f"{code}/{book_key}: curated e-book translation source hash is missing or stale; this book must omit the locale")
        if isinstance(translated, dict) and translated:
            # Only title and overview are required by the product-page renderer.
            # Subtitle, strapline and audience are optional editorial enhancements;
            # do not block every locale when an optional field is legitimately absent.
            required_fields = ("title", "subtitle", "strapline", "overview", "audience", "cta", "format", "structure", "delivery")
            optional_fields = ()
            for field in required_fields:
                value = translated.get(field)
                minimum_length = {"title": 1, "subtitle": 8, "strapline": 8, "overview": 80, "audience": 30, "cta": 8, "format": 8, "structure": 3, "delivery": 8}[field]
                if not isinstance(value, str) or len(value.strip()) < minimum_length:
                    warnings.append(f"{code}/{book_key}: missing or implausibly short curated e-book {field} (minimum {minimum_length}); this book must omit the locale")
                elif re.search(r"(.)\1{5,}", value, re.I) or re.search(r"add to wishlist|powered by gumroad|more from this creator|explore our collection|^\s*(?:share|compartir|partager)\s*$", value, re.I | re.M):
                    warnings.append(f"{code}/{book_key}: corrupted or scraped curated e-book {field}; this book must omit the locale")
            if str(translated.get("overview", "") or "").strip() == str(source_copy.get("en", {}).get("overview", "") or "").strip():
                warnings.append(f"{code}/{book_key}: curated e-book overview is still English; this book must omit the locale")
            if any(ui.get(key) == english.get(key) for key in ("landingBuy", "landingLanguage", "landingDelivery")):
                warnings.append(f"{code}: critical product-page UI labels remain in English; affected product pages must omit the locale")
            for field in ("explore", "takeaways", "package"):
                source_values = source_copy.get("en", {}).get(field, [])
                translated_values = translated.get(field)
                if not isinstance(translated_values, list) or len(translated_values) != len(source_values):
                    warnings.append(f"{code}/{book_key}: curated e-book {field} list is missing or incomplete; this book must omit the locale")
                elif any(not isinstance(value, str) or len(value.strip()) < 10 or re.search(r"(.)\\1{5,}", value, re.I) for value in translated_values):
                    warnings.append(f"{code}/{book_key}: curated e-book {field} contains empty or corrupted items; this book must omit the locale")
            for field in optional_fields:
                value = translated.get(field)
                if value and (not isinstance(value, str) or len(value.strip()) < 8 or re.search(r"(.)\1{5,}", value, re.I) or re.search(r"add to wishlist|powered by gumroad|more from this creator|explore our collection", value, re.I)):
                    warnings.append(f"{code}/{book_key}: optional curated e-book {field} is incomplete or unsafe and will be omitted")
    missing_products = sorted(expected_products - set(products))
    if missing_products:
        warnings.append(f"{code}: {len(missing_products)} published product translations missing")
    extra_products = sorted(set(products) - expected_products)
    if extra_products:
        warnings.append(f"{code}: {len(extra_products)} product translation keys are not in the published catalogue")
    for slug in expected_products:
        item = products.get(slug)
        if not isinstance(item, dict):
            continue
        if code == "ar" and not str(item.get("title_ar", "")).strip():
            errors.append(f"{code}/{slug}: missing Arabic product display title")
        if code == "ar":
            first_line = next((line.strip() for line in str(item.get("full_description", "")).splitlines() if line.strip()), "")
            if re.search(rf"[—–]\s*{re.escape(slug)}$", first_line):
                errors.append(f"{code}/{slug}: internal catalogue slug leaked into the Arabic description heading")
            summary_latin = re.findall(r"\b[A-Za-z]{3,}\b", str(item.get("summary", "")))
            if summary_latin:
                warnings.append(f"{code}/{slug}: English words remain in the Arabic product summary: {', '.join(summary_latin[:6])}")
            file_copy = str((item.get("product_details") or {}).get("files_included", ""))
            if re.search(r"(?:\b\d+ files?\b|\bMB\b|\bKB\b|للزدحام|::|DF, TXT)", file_copy, re.I):
                warnings.append(f"{code}/{slug}: file-included metadata is not fully localized or may be corrupted")
        # Reject obvious scraped Gumroad chrome and placeholder/corruption
        # in all customer-facing translation fields, not merely warn about it.
        for field, value in (item.get("product_details") or {}).items():
            if isinstance(value, str) and (
                len(value) > 500
                or re.search(r"(.)\1{5,}", value, re.I)
                or re.search(r"add to wishlist|powered by gumroad|more from this creator|explore our collection", value, re.I)
            ):
                if item.get("_translation_status") == "editorially-reviewed":
                    errors.append(f"{code}/{slug}: unsafe or page-scraped approved product_details.{field}")
                else:
                    # Machine-generated detail fields are independently filtered
                    # by translation_text_is_safe() before rendering. Keep them
                    # out of the page and report them without failing the locale.
                    warnings.append(f"{code}/{slug}: unsafe unreviewed product_details.{field} will be omitted from product pages")
        if item.get("_translation_status") == "editorially-reviewed":
            for field in ("summary", "full_description", "category"):
                approved_value = str(item.get(field, ""))
                if re.search(r"(.)\1{5,}", approved_value, re.I):
                    errors.append(f"{code}/{slug}: repeated-character corruption in approved {field}")
                if re.search(r"add to wishlist|powered by gumroad|more from this creator|explore our collection", approved_value, re.I):
                    errors.append(f"{code}/{slug}: Gumroad page chrome leaked into approved {field}")
        for field in ("summary", "full_description", "category"):
            value = item.get(field)
            if not isinstance(value, str) or not value.strip():
                message=f"{code}/{slug}: missing, empty, or invalid {field}"
                (errors if item.get("_translation_status") == "editorially-reviewed" else warnings).append(message + (" (approved copy requires correction)" if item.get("_translation_status") == "editorially-reviewed" else " (this product must omit the locale until its field is safe)"))
                continue
            if "\ufffd" in value:
                errors.append(f"{code}/{slug}: Unicode replacement character in {field}")
            if re.search(r"(?:Ã.|Â.|Ø[ء-ي]|Ù[ء-ي])", value):
                warnings.append(f"{code}/{slug}: possible mojibake in {field}")
            entities = re.findall(r"&(?:quot|apos|amp|lt|gt);", value)
            if entities:
                warnings.append(f"{code}/{slug}: {len(entities)} HTML entities remain in {field}; renderer must decode before escaping")
            latin_words = re.findall(r"\b[A-Za-z]{3,}\b", value)
            arabic_chars = re.findall(r"[\u0600-\u06FF]", value)
            if len(latin_words) >= 8 and len(arabic_chars) < len(latin_words) * 2:
                warnings.append(f"{code}/{slug}: substantial Latin-script copy remains in {field} ({len(latin_words)} words)")
        source_product = source_products.get(slug, {})
        source_fields = {k: source_product.get(k) for k in ("summary", "full_description", "category") if source_product.get(k)}
        source_fields["product_details"] = source_product.get("product_details") or {}
        expected_hash = __import__("hashlib").sha256(json.dumps(source_fields, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
        if item.get("_source_hash") != expected_hash:
            warnings.append(f"{code}/{slug}: product translation source hash is missing or stale")
        status = item.get("_translation_status", "unmarked")
        if status not in ("editorially-reviewed", "editorial-draft-ai-assisted"):
            warnings.append(f"{code}/{slug}: translation review status is {status}")

# The Arabic hero phrase is a release-critical copy requirement.
arabic_file = ROOT / "locales/ar.json"
if not arabic_file.exists():
    errors.append("Arabic locale file is missing")
else:
    ar = json.loads(arabic_file.read_text(encoding="utf-8"))
    ar_ui = ar.get("ui", {})
    ar_phrase = "فن يحمل حكاية."
    ar_text = " ".join([
        str(canonical.get("ar", {}).get("heroTitle", "")),
        str(ar_ui.get("heroTitle", "")),
        str(ar_ui.get("tagline", "")),
    ])
    plain_ar_text = " ".join(re.sub(r"<[^>]+>", " ", ar_text).split())
    if ar_phrase not in plain_ar_text:
        errors.append("Arabic required phrase 'فن يحمل حكاية.' not found in canonical or locale UI copy")
    if "فن يحمل حتة." in source or "فن يحمل حتة." in json.dumps(ar, ensure_ascii=False):
        errors.append("Incorrect Arabic phrase 'فن يحمل حتة.' detected")
    if ar.get("_ui_reviewed") is not True or ar.get("_ui_translation_status") != "editorially-reviewed":
        errors.append("Arabic UI is not marked as editorially reviewed")
    if not any(entry.get("code") == "ar" and entry.get("rtl") is True for entry in registry.get("languages", [])):
        errors.append("Arabic is not registered as an RTL language")
    if 'document.documentElement.dir=rtl?"rtl":"ltr"' not in source:
        errors.append("Homepage language script does not set document direction")
    if 'document.documentElement.dir=rtl?"rtl":"ltr"' not in landing_source:
        errors.append("Product-page language script does not set document direction")
    if "available!==false" not in source or "available!==false" not in landing_source:
        errors.append("Homepage or product-page language selector does not filter unavailable locales")
    if "hogDefaultHtml" not in landing_source:
        errors.append("Product-page language switcher does not restore original content when changing languages")

ar_product_status={"editorially-reviewed":0,"editorial-draft-ai-assisted":0,"unmarked-or-machine":0}
if arabic_file.exists():
    ar_data=json.loads(arabic_file.read_text(encoding="utf-8"))
    for item in ar_data.get("products",{}).values():
        status=item.get("_translation_status")
        if status in ("editorially-reviewed","editorial-draft-ai-assisted"):
            ar_product_status[status]+=1
        else:
            ar_product_status["unmarked-or-machine"]+=1

print("LOCALE QUALITY SUMMARY")
print(f"Registered non-English languages: {counts['registered']}")
print(f"Locale files present: {counts['files']}")
print(f"UI review status: reviewed={counts['reviewed']}, machine-unreviewed={counts['machine']}, unmarked={counts['unmarked']}")
print(f"Published products in catalogue: {len(expected_products)}")
print("Arabic product copy status: " + ", ".join(f"{k}={v}" for k,v in ar_product_status.items()))
if rtl_missing:
    print("RTL locales without files: " + ", ".join(rtl_missing))
for warning in warnings:
    print("WARNING: " + warning)
for error in errors:
    print("ERROR: " + error)
if errors:
    print(f"FAILED: {len(errors)} error(s), {len(warnings)} warning(s)")
    sys.exit(1)
print(f"PASSED: no structural locale errors; {len(warnings)} warning(s) require localization/editorial follow-up.")
