# Chapter 6 — Data Quality, References and Assessment Audit

**Date:** 2026-12-05  
**Artifact:** `AI_MASTERY_ACADEMY_COURSE01_AR_v2.2_WORKING_ARABIC_FIGURES.epub`  
**Status:** PARTIAL PASS — not approved for release.

## Scope confirmed
The chapter covers data vs information/knowledge, data types and structures, data sources, collection, quality, cleaning/preprocessing, labels, training/validation/test splits, feature engineering, bias, leakage, big data, synthetic data, a fictional demand-forecasting case, a small data-quality lab, assessment, project, summary, glossary and references.

## Strengths to preserve
1. The fictional demand-forecasting case correctly treats this as a time-dependent prediction problem and recommends chronological training/validation/test periods rather than random mixing.
2. It includes MAE and RMSE and appropriately warns that MAPE is problematic when actual values are zero or close to zero.
3. The lab explicitly labels its sample data as hypothetical and states that no code or real experiment was run.
4. The lab asks learners to inspect missing values, implausible values, duplicates, and to investigate outliers before deleting them.
5. The chapter correctly rejects the assumptions that more data necessarily means better performance and that synthetic data automatically guarantees privacy.
6. The assessment covers data structure, training/validation, leakage, quality, feature engineering, selection bias, outliers and synthetic data.

## Technical refinements
1. Define data quality dimensions operationally: accuracy, completeness, consistency, timeliness, validity, uniqueness and representativeness; distinguish data quality from representativeness/fairness.
2. Clarify that a dataset can be accurate yet unrepresentative, and that labels can be consistently wrong.
3. Explain missingness mechanisms (MCAR/MAR/MNAR) at an introductory level before recommending imputation; never imply one universal imputation method.
4. For outliers, distinguish data-entry errors from rare but valid events; avoid automatic deletion or winsorization without domain review.
5. Expand leakage examples: target leakage, temporal leakage, group/entity leakage, and preprocessing leakage. State that preprocessing transformations are fitted only on training data, then applied to validation/test.
6. Synthetic data can reproduce sensitive patterns or leak information; require utility, privacy and representativeness checks before use.
7. Data rights, provenance, consent/legal basis, licensing, retention, access and deletion should be explicit in the project deliverables.
8. The forecasting case should distinguish demand from observed sales when products are unavailable or stockouts censor demand; add a baseline forecast for comparison.
9. MAPE is undefined or unstable around zero; recommend MAE/RMSE or a carefully selected alternative depending on the task and scale.
10. Distinguish data drift from concept drift and from label/measurement changes.

## Assessment audit
- Ten MCQ answers checked against supplied wording: B, A, B, A, B, A, B, A, C, B — consistent.
- Eight true/false statements and key checked: False, True, False, True, False, True, True, False — consistent.
- Short-answer guidance aligns with the prompts.
- Project rubric arithmetic must be checked in the full section before approval; required deliverables are well aligned to dataset design and responsible use.

## References
The chapter lists Han, Kamber & Pei (2011); Géron (2022); James et al. (2023); Bishop (2006); Kuhn & Johnson (2019); Sculley et al. (2015); Gebru et al. (2021); Mitchell et al. (2019); NIST AI RMF and OECD AI Principles. This is a useful start, but several entries lack complete publication details, stable links, or exact in-text citation placement. Add direct authoritative references for data leakage, data documentation/datasheets, dataset provenance and synthetic-data privacy where those claims are made.

## Pedagogical additions
- Add a small dataset quality checklist worksheet.
- Add a chronological split illustration with a leakage counterexample.
- Add a worked example calculating MAE and RMSE, and explain why MAPE fails when actual demand is zero.
- Add a short exercise distinguishing outlier, error, rare valid event and distribution shift.
- Add a data card/datasheet template for the project.

## Release decision
Core content is sound and the case/lab are responsibly labelled. The chapter is NOT APPROVED until source mapping, complete project rubric check, visual QA and synchronized PDF export are complete.