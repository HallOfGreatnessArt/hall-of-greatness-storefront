#!/usr/bin/env python3
"""Fill missing product-page translations for newly synced Gumroad products.

Uses free Argos Translate models. It never edits UI dictionaries, ebook copy,
Gumroad source data, existing product translations, or editorially reviewed copy.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG_PATH = ROOT / "catalog-data.json"
REGISTRY_PATH = ROOT / "locales" / "languages.json"
CODE_MAP = {"zh-CN": "zh", "pt": "pt", "fa": "fa", "he": "he", "ar": "ar"}
EDITORIAL_STATUSES = {"editorial-draft-ai-assisted", "editorially-reviewed"}


def digest(value: object) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()


def load_inputs():
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    registry = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))["languages"]
    report_path = ROOT / "public-gumroad-discovery-report.json"
    report = json.loads(report_path.read_text(encoding="utf-8")) if report_path.exists() else {}
    imported = report.get("new_products_imported") or []
    # Strictly limit this automation to products discovered/imported in this run.
    # Never bulk-backfill the existing catalogue or overwrite established translations.
    imported_keys = {str(value).strip().lower() for value in imported if str(value).strip()}
    products = [
        p for p in catalog["products"]
        if p.get("published") and p.get("permalink")
        and str(p["permalink"]).strip().lower() in imported_keys
    ]
    languages = [
        item for item in registry
        if item.get("code") != "en" and item.get("available") is True
    ]
    return products, languages


def product_fields(product: dict) -> dict:
    fields = {
        key: product.get(key)
        for key in ("summary", "full_description", "category")
        if product.get(key)
    }
    fields["product_details"] = product.get("product_details") or {}
    return fields


def pending_for_language(products: list[dict], code: str, locale: dict) -> list[tuple[dict, dict]]:
    translated_products = locale.get("products") or {}
    pending = []
    for product in products:
        key = product["permalink"]
        fields = product_fields(product)
        existing = translated_products.get(key)
        if not existing:
            pending.append((product, fields))
            continue
        # Existing translations are immutable in this automatic workflow.
        # A pre-existing partial/stale translation is not overwritten; it is
        # reported for review and remains hidden by the page-readiness manifest.
    return pending


def write_github_output(has_pending: bool) -> None:
    output = os.environ.get("GITHUB_OUTPUT")
    if output:
        with open(output, "a", encoding="utf-8") as handle:
            handle.write(f"has_pending={'true' if has_pending else 'false'}\n")


def main() -> int:
    products, languages = load_inputs()
    if not products:
        print("No newly discovered Gumroad products in this run; existing catalogue translations are untouched.")
        write_github_output(False)
        return 0
    pending_total = 0
    for language in languages:
        code = language["code"]
        path = ROOT / "locales" / f"{code}.json"
        try:
            locale = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        except (OSError, json.JSONDecodeError):
            locale = {}
        pending_total += len(pending_for_language(products, code, locale))

    if "--check-only" in sys.argv:
        has_pending = pending_total > 0
        print(f"New product translations pending: {pending_total}")
        write_github_output(has_pending)
        return 0
    if pending_total == 0:
        print("All eligible product translations are already present; nothing to do.")
        return 0

    try:
        import argostranslate.package
        import argostranslate.translate
    except Exception as exc:
        print(f"WARNING: Argos Translate is unavailable; product pages will safely remain English-only: {exc}")
        return 0

    try:
        print("Refreshing free Argos Translate model index...", flush=True)
        argostranslate.package.update_package_index()
        available_packages = argostranslate.package.get_available_packages()
    except Exception as exc:
        print(f"WARNING: Could not refresh Argos model index; no translations changed: {exc}")
        return 0

    translator_cache = {}

    def get_translator(code: str):
        target = CODE_MAP.get(code, code)
        if target in translator_cache:
            return translator_cache[target]
        installed = argostranslate.translate.get_installed_languages()
        source = next((item for item in installed if item.code == "en"), None)
        destination = next((item for item in installed if item.code == target), None)
        translator = source.get_translation(destination) if source and destination else None
        if translator:
            translator_cache[target] = translator
            return translator
        package = next(
            (item for item in available_packages if item.from_code == "en" and item.to_code == target),
            None,
        )
        if package is None:
            print(f"NO MODEL: en -> {target}; this product language remains unavailable.")
            translator_cache[target] = None
            return None
        try:
            print(f"Installing free Argos model en -> {target}...", flush=True)
            argostranslate.package.install_from_path(package.download())
            installed = argostranslate.translate.get_installed_languages()
            source = next(item for item in installed if item.code == "en")
            destination = next(item for item in installed if item.code == target)
            translator = source.get_translation(destination)
            translator_cache[target] = translator
            return translator
        except Exception as exc:
            print(f"MODEL ERROR {target}: {exc}; keeping English fallback.")
            translator_cache[target] = None
            return None

    translated_count = 0
    for language in languages:
        code = language["code"]
        path = ROOT / "locales" / f"{code}.json"
        try:
            locale = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        except (OSError, json.JSONDecodeError):
            print(f"WARNING: Cannot read {path}; skipping {code}.")
            continue

        pending = pending_for_language(products, code, locale)
        if not pending:
            continue
        translator = get_translator(code)
        if translator is None:
            continue

        translated_products = locale.setdefault("products", {})
        changed = False
        for product, fields in pending:
            permalink = product["permalink"]
            flat_values = []
            flat_keys = []
            for field, value in fields.items():
                if field == "product_details":
                    for detail_key, detail_value in value.items():
                        if detail_value:
                            flat_keys.append(("detail", detail_key))
                            flat_values.append(str(detail_value))
                elif value:
                    flat_keys.append((field, None))
                    flat_values.append(str(value))

            if code == "ar" and product.get("name"):
                flat_keys.append(("title_ar", None))
                flat_values.append(str(product["name"]))

            try:
                values = [translator.translate(value) for value in flat_values]
            except Exception as exc:
                print(f"TRANSLATION ERROR {code}/{permalink}: {exc}; no partial entry saved.")
                continue
            if len(values) != len(flat_keys) or any(not isinstance(value, str) or not value.strip() for value in values):
                print(f"INCOMPLETE TRANSLATION {code}/{permalink}; no partial entry saved.")
                continue

            item = {}
            for (field, detail_key), value in zip(flat_keys, values):
                if field == "detail":
                    item.setdefault("product_details", {})[detail_key] = value.strip()
                else:
                    item[field] = value.strip()
            item["_source_hash"] = digest(fields)
            item["_translation_status"] = "machine-generated-unreviewed"
            if code == "ar" and "title_ar" in item:
                item["_title_translation_status"] = "machine-generated-unreviewed"
            translated_products[permalink] = item
            translated_count += 1
            changed = True
            print(f"Translated new product {permalink} -> {code}.")

        if changed:
            path.parent.mkdir(parents=True, exist_ok=True)
            temporary = path.with_suffix(path.suffix + ".tmp")
            temporary.write_text(
                json.dumps(locale, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            temporary.replace(path)

    print(f"New product translations created: {translated_count}.")
    print("Existing translations, UI dictionaries, ebook copy, and Gumroad data were not modified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
