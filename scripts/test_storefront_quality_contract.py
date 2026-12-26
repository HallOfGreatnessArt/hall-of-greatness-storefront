#!/usr/bin/env python3
"""Permanent contract tests for all current and future published storefront products."""
from __future__ import annotations
import difflib, json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALID_TYPES = {"art-decor", "ebook", "course", "lifestyle"}

def read_json(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))

def snapshot():
    return {str(p.relative_to(ROOT)): p.read_bytes()
            for p in sorted((ROOT / "landing").glob("*/index.html"))}

def main():
    products = [p for p in read_json("catalog-data.json").get("products", [])
                if p.get("published") is True]
    assert products, "Published catalogue must not be empty"
    permalinks = [str(p.get("permalink", "")).strip() for p in products]
    slugs = [str(p.get("landing_slug", "")).strip() for p in products]
    assert all(permalinks) and len(permalinks) == len(set(permalinks)), "Missing/duplicate published permalinks"
    assert all(slugs) and len(slugs) == len(set(slugs)), "Missing/duplicate landing slugs"
    for p in products:
        assert p.get("content_type") in VALID_TYPES, f"{p.get('permalink')}: invalid section type"

    manifest = read_json("locales/product-language-availability.json")
    availability = manifest.get("products", {})
    aliases = manifest.get("aliases", {})
    assert set(availability) == set(permalinks), (
        f"Language registry mismatch: missing={sorted(set(permalinks)-set(availability))}; "
        f"stale={sorted(set(availability)-set(permalinks))}"
    )
    enabled = {x["code"] for x in read_json("locales/languages.json").get("languages", [])
               if x.get("available") is True}
    locale_cache = {}
    for p in products:
        key, codes = p["permalink"], availability[p["permalink"]]
        expected_aliases = list(dict.fromkeys(x for x in p.get("permalink_aliases", []) if x and x != key))
        assert aliases.get(key, []) == expected_aliases, f"{key}: canonical/legacy locale aliases missing from manifest"
        assert isinstance(codes, list) and "en" in codes, f"{key}: English must be available"
        assert len(codes) == len(set(codes)), f"{key}: duplicate language codes"
        assert not (set(codes) - enabled), f"{key}: globally unavailable language enabled"
        lookup_keys = [key, *expected_aliases]
        for code in set(codes) - {"en"}:
            if code not in locale_cache:
                locale_cache[code] = read_json(f"locales/{code}.json")
            locale = locale_cache[code]
            assert locale.get("_ui_reviewed") is True and locale.get("_ui_translation_status") == "editorially-reviewed", (
                f"{key}/{code}: product page exposes an unreviewed interface translation"
            )
            section = "ebooks" if p.get("content_type") == "ebook" else "products"
            dictionary = locale.get(section, {})
            translated = next((dictionary.get(alias) for alias in lookup_keys if isinstance(dictionary.get(alias), dict)), None)
            assert translated, f"{key}/{code}: language is enabled without canonical or legacy product copy"
            assert translated.get("_translation_status") == "editorially-reviewed", (
                f"{key}/{code}: product page exposes unreviewed product copy"
            )

    commands = ([sys.executable, "scripts/generate_landing_pages.py"],
                [sys.executable, "scripts/enhance_landing_pages.py"])
    for cmd in commands:
        subprocess.run(cmd, cwd=ROOT, check=True, capture_output=True, text=True)
    first = snapshot()
    assert first, "Generation produced no landing pages"
    for cmd in commands:
        subprocess.run(cmd, cwd=ROOT, check=True, capture_output=True, text=True)
    second = snapshot()
    assert first.keys() == second.keys(), "Repeated generation changed the landing-page set"
    changed = [p for p in first if first[p] != second[p]]
    if changed:
        print(f"IDEMPOTENCY DIAGNOSTIC: {len(changed)} page(s) changed on the repeated pass.")
        for path in changed[:3]:
            before = first[path].decode("utf-8", errors="replace").splitlines()
            after = second[path].decode("utf-8", errors="replace").splitlines()
            diff = list(difflib.unified_diff(
                before, after, fromfile=f"first-pass/{path}",
                tofile=f"second-pass/{path}", lineterm=""
            ))
            print("\\n".join(diff[:100]))
        if len(changed) > 3:
            print(f"Additional changed pages omitted from diff: {len(changed) - 3}")
    assert not changed, f"Generation is not idempotent; changed pages: {changed}"
    assert len(second) == len(products), f"Expected {len(products)} pages, found {len(second)}"
    print(f"PRODUCTION QUALITY CONTRACT PASSED: {len(products)} products; taxonomy, localization registry, and idempotent generation.")
if __name__ == "__main__":
    main()
