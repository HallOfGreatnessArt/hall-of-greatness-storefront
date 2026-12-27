# Batch 07 — Pedagogical Enhancements to Chapters 3–5

**Date:** 2026-12-05  
**Input:** `AI_MASTERY_ACADEMY_COURSE01_AR_v2.2_WORKING_ARABIC_FIGURES.epub`  
**Output:** `AI_MASTERY_ACADEMY_COURSE01_AR_v2.3_WORKING_PEDAGOGICAL_ENHANCEMENTS.epub`  
**Output SHA-256:** `4f3a0d26254f7e9fade77ee945110753b11b7feed69f8e7a0afadcf6b8928f94`

## Implemented changes

### Chapter 3 — Model evaluation and data splitting
- Added a worked confusion-matrix example with TP, FP, FN and TN.
- Calculated Accuracy, Precision, Recall and F1 from explicitly hypothetical values.
- Explained why metric choice depends on the relative cost of errors.
- Added a decision guide for random, stratified, chronological and group-aware splitting.
- Added a clear leakage-prevention rule: fit preprocessing only on training data, then apply the learned transformation to validation/test data; do not use the test set for model selection.

### Chapter 4 — Forward and backward chaining
- Added one shared rule/fact example.
- Traced forward chaining from facts to derived actions.
- Traced backward chaining from a goal to the conditions and facts needed to support it.
- Clarified that rule priority, conflict resolution and available facts can affect engine behavior.
- Marked the maintenance example as educational, not operational guidance.

### Chapter 5 — Training workflow and agent safeguards
- Added the distinct roles of training, validation and test sets.
- Clarified that production data does not automatically become training data.
- Added controls for least privilege, allow-listed tools, human confirmation for consequential actions, untrusted retrieved content, audit logs, rate limits and emergency stop/escalation.
- Clarified that human oversight requires actual authority and ability to intervene.

## Technical validation
- ZIP archive integrity: PASS.
- EPUB mimetype first and uncompressed: PASS.
- All XHTML, OPF, XML and SVG package documents parsed successfully: PASS.
- New instructional callout style added to the EPUB stylesheet.
- The EPUB binary is a local working artifact; this audit log records its hash. The binary itself is not yet committed to GitHub.

## Limitations
- No EPUBCheck run yet.
- No reader/device visual QA yet.
- No PDF regeneration yet.
- These additions are limited to Chapters 3–5; the remaining chapter-level audit recommendations are still open.

**Release status: INTERNAL WORKING ONLY — NOT APPROVED FOR SALE.**
