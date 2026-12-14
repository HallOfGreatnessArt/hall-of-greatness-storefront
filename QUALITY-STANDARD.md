# HALL OF GREATNESS Storefront Production Quality Standard

**Status:** Official production standard  
**Scope:** Every currently published product and every product discovered or published in the future.  
**Enforcement:** GitHub Actions; a failed mandatory gate blocks deployment.

## Mandatory rules

1. Gumroad identity, publication state, canonical URL, price, and tags are read in read-only mode. Storefront QA must never edit Gumroad products, prices, files, covers, URLs, or publication state.
2. Every published product maps to exactly one supported section: `art-decor`, `ebook`, `course`, or `lifestyle`. Arabic and English tags are normalized consistently. Conflicting/unknown classifications fail closed; existing ebook classifications cannot be silently converted.
3. Every published product has one unique permalink, one unique landing slug, and exactly one generated landing page. Validate identity, cover, canonical URL, visible and checkout price, type-specific modules, SEO metadata, and local assets.
4. Artwork, e-book, course, and lifestyle pages retain their own buyer experience. Category-inappropriate modules are release blockers.
5. English is required for every product. Additional languages appear only when enabled in `locales/product-language-availability.json` and backed by actual product content. Draft/unreviewed translations are not publishable. Arabic RTL/LTR and language switching are browser-tested.
6. Generation must be idempotent: two runs of the page generator/enhancer with unchanged inputs produce byte-identical landing pages. Duplicate IDs/attributes and repeated modules block release.
7. Chromium and responsive checks cover the homepage and every product page.
8. Sitemap, robots.txt, canonical metadata, directory parity, trust pages, and live reachability are validated. A release is fully green only when both validation and deployment/live checks pass.

## Mandatory release sequence

`discover → read-only Gumroad sync → classify → generate → idempotency contract → catalogue/structure/SEO checks → Chromium/responsive checks → deploy → live browser/sitemap checks`

The deploy job must depend on all pre-deployment validation. No failed mandatory gate may be bypassed.

## Change control

- Production changes are developed on a dedicated branch and reviewed in a PR before merge.
- Keep successful `main` unchanged while proposed hardening is under review.
- Never change Gumroad commercial data or buyer files as part of QA.
- Every newly discovered production regression becomes a permanent automated test.

## Reliability boundary

Automation reduces repeat failures but cannot guarantee zero defects forever. External Gumroad/GitHub changes, outages, browser updates, and new product formats may require maintenance. The standard therefore enforces continuous checks and fail-closed deployment rather than claiming infallibility.
