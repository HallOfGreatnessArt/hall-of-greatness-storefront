# Cross-Format Visual and Figure Asset Audit — Batch 04

**Date:** 2026-12-05  
**Files:** V2.0 EPUB, V2.0 WORKING EPUB, V2.0 FINAL_LAYOUT PDF  
**Status:** Verified findings; corrective action required.

## 1. Critical figure-loss finding

The supplied V2.0 EPUB contains two SVG teaching figures:
- `OEBPS/images/ai_ml_dl_hierarchy.svg`, referenced in Chapter 3.
- `OEBPS/images/ai_system_lifecycle.svg`, referenced in Chapter 5.

Both figures are included in the V2.0 EPUB manifest and referenced by XHTML image elements with English alt text.

The supplied V2.0 WORKING EPUB contains **zero image assets** and no corresponding image manifest entries. Therefore, moving from V2.0 EPUB to WORKING removed both figures. This is a regression, not merely a missing placeholder. The Chapter 3 and Chapter 5 figure captions were also absent from WORKING.

The existing SVGs are English-only. They should be retained as source references but redesigned or localized into Arabic-first, RTL-friendly instructional graphics before release. The lifecycle diagram should also be checked against the fuller lifecycle explanation in Chapter 1 and Chapter 5; the current SVG shows data/input, prepare/clean, train/model, evaluate/test, deploy/use, monitor/improve, but does not explicitly show task definition, inference, human review, incident handling, or controlled rollback/shutdown.

## 2. PDF visual inspection — pages 17–18

Rendered and inspected pages 17 and 18 of `AI_MASTERY_ACADEMY_COURSE01_AR_v2.0_FINAL_LAYOUT.pdf`.

Observed:
- Arabic glyphs and RTL paragraph flow are readable in the inspected pages.
- The comparison content is rendered as nested bullets rather than a true tabular comparison in the PDF, despite the EPUB V2.0 containing a structured table.
- The comparison begins on page 17 and continues into page 18, so the learner must carry the comparison across a page break.
- Page 18 continues directly into section 1.5. The transition is legible, but the comparison would be easier to scan if the PDF used a properly designed RTL table with repeated column headers or a compact comparison card layout.
- These two pages are only a sample, not proof that all 346 pages have been visually approved.

## 3. Chapter 9 summary false-positive correction

An earlier automated check searched only for the exact phrase `ملخص الفصل` and flagged Chapter 9. Direct inspection of Chapter 9's section headings shows `الملخص العلمي للفصل`. Chapter 9 does have a closing summary. Remove the earlier flag; the chapter still requires normal content and assessment review.

## 4. Required remediation

1. Restore both missing figure assets to the working EPUB, but do not simply copy the English-only SVGs into the final Arabic release without editorial localization.
2. Produce Arabic-first SVGs with correct RTL text, readable labels, consistent visual style, captions, numbering, and descriptive alt text.
3. Reconcile each figure's nearby prose and in-text caption so that the text does not refer to an absent or differently named figure.
4. Build a genuine RTL PDF comparison table or a well-designed accessible comparison layout; do not flatten it into a long sequence of bullets.
5. Add figure-presence and figure-reference checks to the EPUB build/QA checklist.
6. Render and inspect representative pages from every chapter plus all tables, figures, assessment pages, and front/back matter.

## 5. Release decision

The current WORKING EPUB has a confirmed loss of two existing SVG teaching assets. The supplied PDF's Chapter 1 comparison is readable but not presented as a true table in the inspected pages. These are release blockers for the final synchronized package.

No original supplied file has been overwritten.
