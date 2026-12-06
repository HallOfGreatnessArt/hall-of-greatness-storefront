# Batch 08 — Merge and QA of Pedagogical Enhancements

**Date:** 2026-12-05  
**Output:** `AI_MASTERY_ACADEMY_COURSE01_AR_v2.4_WORKING_MERGED_CH02_CH03_CH04_CH05.epub`  
**SHA-256:** `0a0d3cd994be3af786b18d7ea9fd12118b1650bd4d400b686e09f88ccd200ffc`  
**Status:** MERGED WORKING BUILD — NOT APPROVED FOR SALE.

## Why this merge was necessary
Two separate V2.3 working derivatives existed:
- `V2.3_WORKING_CH02_HISTORY_SOURCES`: Chapter 2 DENDRAL history and citations were updated.
- `V2.3_WORKING_PEDAGOGICAL_ENHANCEMENTS`: Chapters 3–5 received additional instructional content, but it did not include the Chapter 2 historical source enhancement.

Neither derivative alone contained all of the improvements. Batch 08 reconciles them without discarding either set.

## Changes included in the merged build
The base is the pedagogical-enhancements derivative. Its Chapter 2 XHTML was replaced with the historically enhanced Chapter 2 XHTML from the other V2.3 derivative. All other files, including the revised CSS and Chapters 3–5, were preserved from the pedagogical derivative.

### Chapter 2
- DENDRAL project start clarified as 1965 at Stanford.
- Distinguishes project start from later technical memoranda and publications.
- Adds Feigenbaum (1977) and Lindsay et al. (1993) in-text and bibliography references.

### Chapter 3
- Adds a worked confusion-matrix example with 100 hypothetical messages.
- TP=16, FP=4, FN=9, TN=71.
- Precision=80%, Recall=64%, Accuracy=87%, F1 approximately 71.1%.
- Explicitly labels data as hypothetical and explains why metric choice depends on error costs.
- Adds random, stratified, chronological and group-aware split guidance.
- States that preprocessing is fitted on training data only and then applied to validation/test; test data must not be used for model selection.

### Chapter 4
- Adds one worked forward- and backward-chaining example using a fictional maintenance rule system.
- Explains that rule priority, conflict resolution and available facts can affect operational results.
- Clearly labels the example as educational, not real maintenance instructions.

### Chapter 5
- Adds a clear training/validation/test explanation and distinguishes production monitoring data from training data.
- Adds agent safeguards: least privilege, allow-listed tools/actions, confirmation for consequential actions, treatment of retrieved content as untrusted data, logging, operational limits, emergency stop/escalation, and adversarial testing.
- Clarifies that human approval must include actual authority and capacity to reject or stop.

## Validation performed
- ZIP integrity test: PASS.
- EPUB mimetype is first and uncompressed: PASS.
- All 15 XML/OPF/XHTML/SVG/NCX package documents parsed: PASS.
- Package retains 21 entries.
- Confirmed required merged content is present in Chapters 2, 3, 4 and 5.
- File size: 529,710 bytes.
- SHA-256 recorded above.

## Limitations / release gates
- EPUBCheck has not been run.
- No real e-reader/device rendering QA has been completed.
- Full course citation-to-claim mapping remains open.
- Complete visual review and synchronized PDF regeneration remain open.
- This merge resolves the two V2.3 branches' content overlap only; it does not certify the full book for sale.

## Source-of-truth decision
For the next development step, V2.4 is the current working build because it includes both the Chapter 2 historical enhancement and the Chapters 3–5 pedagogical additions. Keep both V2.3 derivatives as traceable predecessors; do not overwrite or delete them.
