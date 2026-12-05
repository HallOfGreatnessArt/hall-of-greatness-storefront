# Chapter 3 and Chapter 5 — Arabic Figure Restoration Batch 05

**Date:** 2026-12-05  
**Input:** `AI_MASTERY_ACADEMY_COURSE01_AR_v2.1.1_WORKING_CH01_REFINED.epub`  
**Output:** `AI_MASTERY_ACADEMY_COURSE01_AR_v2.2_WORKING_ARABIC_FIGURES.epub`  
**Status:** WORKING — not approved for sale.

## Work completed
1. Restored the two teaching figures that were present in V2.0 EPUB but absent from V2.0 WORKING:
   - Chapter 3: AI / ML / DL conceptual hierarchy.
   - Chapter 5: AI system lifecycle.
2. Replaced the Chapter 3 plain-text box drawing with an actual Arabic-first SVG figure.
3. Added an Arabic-first lifecycle SVG to Chapter 5 near the system monitoring section.
4. Added meaningful Arabic alternative text and figure captions.
5. Added both SVG assets to the EPUB package manifest.
6. Added responsive figure/caption styling without modifying the original supplied files.

## Diagram design decisions
- Chapter 3 visualizes the nested relationship AI ⊃ ML ⊃ DL and explicitly states that AI is broader than ML and deep learning.
- Chapter 5 shows goal/risk definition, data preparation, model training or configuration, evaluation, deployment/inference, monitoring and human review. The loop is labelled as controlled reassessment/improvement, not automatic learning after every use.

## Validation
- ZIP integrity: PASS.
- EPUB mimetype first and uncompressed: PASS.
- XML/XHTML/SVG parsing: PASS.
- Two SVG files declared in manifest: PASS.
- Chapter 3 figure reference and alt text: PASS.
- Chapter 5 figure reference and alt text: PASS.
- Chapter 1 fixes preserved: PASS (one OECD warning; one consolidated case-study evaluation section).

**SHA-256:** `4bd1531ab312f02fc00b6099ad0ed374036a073ed478117d2db8f55913a5829a`

## Remaining limitations
- Arabic text shaping and SVG rendering must still be visually checked in multiple EPUB readers.
- SVGs are original vector teaching assets but have not yet undergone final art-direction approval.
- EPUBCheck has not been run.
- PDF has not yet been rebuilt from the same canonical source.
- Chapter 1 claim-level citation mapping and all remaining chapter audits are still open.

## Current release decision
This is a working EPUB derivative, not a commercial release. No supplied source file was overwritten.
