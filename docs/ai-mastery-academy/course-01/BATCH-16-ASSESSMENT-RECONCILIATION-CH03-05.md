# Batch 16 — Assessment Source Reconciliation Findings (Chapters 3–5)

**Date:** 2026-12-05  
**Compared sources:** V2.10 EPUB chapter XHTML vs. supplied complete Arabic TXT manuscript (v0.1 draft)  
**Purpose:** Identify duplicate/legacy assessment material without silently merging, deleting or replacing questions.  
**Status:** DISCREPANCY INVENTORY — EDITORIAL APPROVAL REQUIRED.

## Evidence from the TXT manuscript
The supplied TXT contains separate numbered assessment blocks after the main content of Chapters 3, 4 and 5:
- Chapter 3: standalone block titled `20. اختبار الفصل الثالث`.
- Chapter 4: standalone block titled `20. اختبار الفصل الرابع`.
- Chapter 5: standalone block titled `21. اختبار الفصل الخامس`.

These blocks occur after the corresponding chapter material in the TXT and are distinct from the in-chapter assessment sections in the current EPUB. The TXT file is an earlier v0.1 manuscript and cannot be presumed to supersede the later EPUB.

## Reconciliation rule
For each of the three chapters, compare:
1. Learning outcomes and covered concepts.
2. Every MCQ stem and all four options.
3. True/false statements.
4. Short-answer prompts.
5. Answer-key entries and explanations.
6. Project/rubric criteria and total points.
7. Terminology and chapter section references.

Classify each question as:
- EXACT DUPLICATE — same wording/options and same intended answer.
- NEAR DUPLICATE — same learning objective but materially different wording/options.
- UNIQUE / COMPLEMENTARY — assesses a distinct objective or adds useful difficulty.
- CONFLICT — inconsistent key, ambiguous wording, outdated content or contradictory scoring.
- UNVERIFIED — cannot be matched confidently.

## Required editorial decisions
- Do not append the standalone TXT blocks wholesale to the EPUB.
- Do not delete the TXT blocks simply because the EPUB already has an assessment.
- Retain the current EPUB assessment as the working baseline unless a verified correction is documented.
- Consider adding only unique, accurate and pedagogically useful questions after author/editor approval.
- Rebuild the answer key only after item-level verification; do not infer answers from option position or a stale key.
- Preserve a question-level provenance record identifying source file and section.

## Chapter 7 structural diagnosis
Direct XHTML inspection confirms that many numbered chapter sections are stored as a single `li` inside an `ol`, with the entire section's prose embedded in that list item. This explains the low semantic-heading count but means a safe repair cannot be a simple list-to-heading replacement. The chapter needs a controlled content-preserving reconstruction that:
- extracts the actual section title and subsection title from the beginning of each block,
- moves explanatory prose into paragraphs,
- preserves genuine ordered lists and their item sequence,
- creates a properly nested heading hierarchy,
- preserves all question text, answer keys, glossary and references,
- validates text equivalence before and after transformation.

A naïve automated conversion risks changing reading order or list semantics and is therefore prohibited.

## Next implementation batch
1. Generate a question-level comparison sheet for Chapters 3–5 (TXT versus EPUB), including answer-key linkage.
2. Resolve each duplicate/near-duplicate/unique/conflict category.
3. Reconstruct Chapter 7 in a separate derivative and run paragraph/text equivalence checks.
4. Normalize Chapter 1 and 2 section headings only after confirming each paragraph is a true section title.
5. Obtain author/editor approval for content-level changes before freezing the canonical source.

**Commercial status:** NOT APPROVED FOR SALE. This batch records source discrepancies and safe reconciliation rules; it does not certify the answer keys.
