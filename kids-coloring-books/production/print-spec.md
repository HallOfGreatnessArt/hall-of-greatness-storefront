# Production Specification — THE SECRET OF THE LOST STAR
**Owner / imprint:** EMAD ALSHAYEB  
**Project code:** HOG-KIDS-001  
**Audience:** Ages 4–8  
**Edition:** English only  
**Status:** Development / preflight not started

## Product definition
An illustrated story-led coloring book. Each story illustration page carries one short passage from the original story. This is a paperback coloring-book interior, not a reflowable Kindle eBook. A separate digital PDF may be prepared for direct sale after its own review.

## Target print setup
- Trim size target: 8.5 × 11 in (portrait).
- Interior: black ink on white paper; confirm current KDP print calculator and cover template before final export.
- Interior PDF: single pages, not spreads; embedded fonts; all placed images at effective 300 DPI or higher at final placed size.
- Artwork master: generate at high resolution (target 4K-class source where supported), then prepare clean print assets; do not claim 4K merely because an image was upscaled.
- Bleed: no bleed by default; keep all artwork inside the safe area. If an illustration intentionally reaches the edge, recalculate page dimensions and use the applicable KDP bleed template.
- Gutter and outside margins: calculate from the final page count using the current KDP template; keep all text and important line art clear of the gutter.
- Page count target: 60 interior pages, subject to final pagination and KDP calculator/template verification.
- Print on one side for coloring: each story/activity art page is followed by an intentionally blank reverse page. Blank backs must remain blank.
- No crop marks, registration marks, printer marks, or visible trim guides in final PDF.

## Page architecture (planning target)
- Pages 1–4: title, copyright, “This Book Belongs To”, and coloring guidance.
- Pages 5–52: 24 story art pages on odd-numbered pages with intentionally blank reverse pages.
- Pages 53–58: three bonus activity pages on pages 53, 55, and 57, each followed by an intentionally blank reverse page.
- Page 59: completion certificate; page 60: intentionally blank reverse. This resolves the activity/certificate count while retaining the 60-page target.

## Typography and footer
- Story copy must be live text, not baked into generated art.
- Use a child-friendly, highly legible sans-serif font with a full commercial print license and embedded font data.
- Use bold or semibold weight, high contrast, generous line spacing, and short line lengths.
- Footer on each printed content page: `@emadalshayeb2026` at bottom left; page number at bottom right.
- Do not add the footer to intentionally blank reverse pages.
- Keep footer baseline and safe margins consistent across all pages.

## Coloring-art standards
- Pure black outlines on pure white background.
- No grayscale, gradients, color fills, pencil textures, hatching, shadows, or large black filled regions.
- Clear closed shapes and broad coloring areas suitable for ages 4–8.
- Strong outer contours, simpler internal detail, uncluttered backgrounds.
- Consistent character model sheets and repeatable proportions.
- Avoid tiny isolated details, overly thin lines, ambiguous overlaps, and cropped limbs/faces.
- Do not reproduce copyrighted characters or imitate a living artist's distinctive style.

## Cover and metadata
- Create a full-color original front cover and coordinated back cover.
- Final cover PDF must use the exact KDP template for final trim size, paper type, ink choice, and page count; spine width must not be guessed.
- Prepare title, subtitle, author, reading age, description, keyword phrases, and relevant categories. Verify availability at upload time.
- Do not place Amazon or KDP logos on the cover.

## Quality gates — all mandatory
1. Story continuity and age-level editorial review.
2. Character consistency review across all 24 illustrations.
3. Page-by-page visual inspection at print size.
4. Pure black/white validation; reject unintended gray pixels or shading.
5. Effective resolution check at placed size; verify 300 DPI minimum.
6. Font embedding and text extraction check.
7. Footer position, ownership text, and page-number sequence check.
8. Page dimensions, page count, blank-back sequence, and safe-margin checks.
9. PDF integrity and print-preflight inspection.
10. Final KDP template check for cover and interior.
11. No release until all checks pass and the owner approves the final proof.

## Repository safety
- Work only in the isolated branch `feature/kids-coloring-secret-lost-star`.
- Do not edit `main`, existing storefront catalogues, localization files, Gumroad records, existing product pages, or production deployment workflows.
- Do not trigger production storefront deployment.
- A draft pull request is for review only; no merge, listing, or publication without explicit owner approval.

## Current limitations
This workspace currently contains a story draft and production specification only. It does not yet contain final illustrations, a composed print PDF, a KDP cover PDF, or a successful KDP preflight. These must not be represented as complete.
