# Batch 10 — Chapter 7 Calibration and Abstention Refinement

**Date:** 2026-12-05  
**Input:** `AI_MASTERY_ACADEMY_COURSE01_AR_v2.5_WORKING_CH06_DATA_QUALITY_REFINEMENT.epub`  
**Output:** `AI_MASTERY_ACADEMY_COURSE01_AR_v2.6_WORKING_CH07_CALIBRATION_REFINEMENT.epub`  
**SHA-256:** `7fa64bcb3e8672e8e1a088b08936c2d3973d1cec057dc9ec9b4826a2708a794d`  
**Status:** INTERNAL WORKING BUILD — NOT APPROVED FOR SALE.

## Source review
Chapter 7 already explained uncertainty types and explicitly cautioned that a model's probability score is not necessarily a calibrated probability. It also covered hallucination, fairness, robustness and human oversight. Batch 10 therefore adds a worked teaching example rather than repeating those existing explanations.

## Change implemented
Added section 15.5, "A teaching example of calibration":
- A model emits 100 predictions with confidence close to 80%.
- If only 60 are correct, this confidence band is overconfident relative to the observed accuracy.
- A well-calibrated model should, across sufficiently large groups of predictions assigned probabilities near 80%, be correct at a rate near 80%, subject to sampling uncertainty.
- Introduces binning predictions by confidence and comparing mean confidence with observed accuracy, with a Reliability Diagram.
- Warns that aggregate calibration does not prove calibration across subgroups, languages or operating conditions.
- Explains abstention/human referral and the trade-off between error and automated coverage.
- Adds the requirement to measure both error and coverage when setting a confidence threshold.

## Validation performed
- ZIP integrity: PASS.
- EPUB mimetype first and uncompressed: PASS.
- All 15 XML/OPF/XHTML/SVG/NCX package documents parse: PASS.
- Required calibration example and terminology confirmed in Chapter 7.
- File size: 530,965 bytes.
- SHA-256 recorded above.

## Limitations
- Official EPUBCheck not run.
- Reader/device rendering QA not run.
- A visual calibration plot has not been created; the text introduces the concept and its interpretation only.
- Claim-level reference mapping and final PDF synchronization remain outstanding.
- This is not a commercial release.

## Version lineage
V2.6 is derived from V2.5, preserving all merged work through Chapter 6 and adding the Chapter 7 calibration refinement. V2.5 remains preserved as a predecessor.
