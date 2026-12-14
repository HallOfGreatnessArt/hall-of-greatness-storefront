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

    availability = read_json("locales/product-language-availability.json").get("products", {})
    assert set(availability) == set(permalinks), (
        f"Language registry mismatch: missing={sorted(set(permalinks)-set(availability))}; "
        f"stale={sorted(set(availability)-set(permalinks))}"
    )
    enabled = {x["code"] for x in read_json("locales/languages.json").get("languages", [])
               if x.get("available") is True}
    ar = read_json("locales/ar.json")
    ar_products, ar_ebooks = ar.get("products", {}), ar.get("ebooks", {})
    for p in products:
        key, codes = p["permalink"], availability[p["permalink"]]
        assert isinstance(codes, list) and "en" in codes, f"{key}: English must be available"
        assert len(codes) == len(set(codes)), f"{key}: duplicate language codes"
        assert not (set(codes) - enabled), f"{key}: globally unavailable language enabled"
        if "ar" in codes:
            assert key in ar_products or key in ar_ebooks, f"{key}: Arabic enabled without product content"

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
