# HALL OF GREATNESS — Four-section product taxonomy

The public storefront has four mutually exclusive product sections, in display order:

| Storefront section | Canonical tag | Catalogue `content_type` |
| --- | --- | --- |
| E-Books | `ebooks` | `ebook` |
| Educational Courses | `courses` | `course` |
| Lifestyle | `lifestyle` | `lifestyle` |
| Art & Decor | `art-decor` | `art-decor` |

## Lifestyle product placement

The two smartphone-personalization products are pinned to Lifestyle:
- `THEROYALDIGITALEXPERIENCE` — THE ROYAL DIGITAL EXPERIENCE — Signature Collection
- `4KLuxuryWallpapersCustomAppIcons` — Luxury Phone Wallpapers & Custom App Icons

These exact-permalink overrides are required because the legacy Gumroad records carry an Art & Decor tag. The classifier removes conflicting section tags from the storefront catalogue for these two products and reapplies Lifestyle on every sync. It does not modify Gumroad product settings, prices, files, covers, purchase URLs, or publication status.

New Lifestyle products should use the canonical `lifestyle` tag. All other products continue to use the existing tags and exact-permalink compatibility classifications.

## Validation

GitHub Actions checks classification, no cross-section duplication, purchase links, landing-page destinations, responsive layout, keyboard navigation, and multilingual UI integrity.
