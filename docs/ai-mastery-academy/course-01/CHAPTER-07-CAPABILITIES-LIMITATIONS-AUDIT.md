# Chapter 7 — Capabilities, Limitations and Assessment Audit

**Date:** 2026-12-05  
**Artifact:** `AI_MASTERY_ACADEMY_COURSE01_AR_v2.2_WORKING_ARABIC_FIGURES.epub`  
**Status:** PARTIAL PASS — not approved for release.

## Scope confirmed
The chapter covers capability vs limitation, narrow/general/superintelligence concepts, pattern recognition, classification/regression/prediction/recommendation/action, language/vision/audio/video, generative models, hallucination, uncertainty, calibration, robustness, reliability, bias, fairness, adversarial attacks, human-in-the-loop/on-the-loop, and evaluation before use.

## Strengths to preserve
1. It insists that performance claims identify model/version/date, task, benchmark/dataset, metric, baseline, sample size and known limitations.
2. It cautions that a benchmark result is not a universal judgment of a system's intelligence.
3. It distinguishes correlation from causation and prediction from recommendation and action.
4. It explains that multimodality does not prove complete understanding.
5. It requires testing in conditions beyond training data and human oversight proportionate to risk.
6. The project explicitly prohibits presenting assumptions as test results and asks for evidence-backed conclusions.

## Refinements required
1. Add calibration and uncertainty examples with a simple reliability diagram or confidence-vs-accuracy table; clarify that a confidence score is not automatically a calibrated probability.
2. Distinguish hallucination, factual error, unsupported inference, retrieval failure and outdated information; they may overlap but are not identical.
3. Add robustness tests for distribution shift, noisy inputs, adversarial manipulation, language/dialect variation and missing context.
4. Clarify that abstention/refusal is useful only when the threshold and fallback path are tested; excessive abstention can also reduce utility.
5. For fairness, identify relevant groups, metrics, trade-offs and context; no single fairness metric is universally sufficient.
6. Clarify that ANI/AGI/ASI is a conceptual teaching taxonomy, not a standardized empirical scale; this caveat is already present and should be retained.
7. Claims tied to Stanford AI Index 2026 need exact report section/table and publication date. Avoid vague “current AI can…” statements without dated evidence.
8. Explain the difference between human-in-the-loop and human-on-the-loop, including actual authority to pause/override, not merely a nominal human presence.

## Assessment audit
The chapter's MCQ and true/false section was checked:
- MCQ key: B, C, B, A, B, A, B, A, B, C — consistent with the ten prompts.
- True/false key: False, True, True, False, True, True, False, True — consistent with the eight statements.
- Five short-answer prompts have corresponding guidance.
- Project rubric totals 100 points (10+15+15+15+10+15+10+10) and includes explicit evidence and safe-use conditions.

## References
The list includes Russell & Norvig, Mitchell, Goodfellow et al., Bishop, NIST AI RMF 1.0 and GenAI Profile, OECD principles, ISO/IEC 22989, Amodei et al., Bender et al., Ji et al., Model Cards, and Stanford AI Index 2026. The sources are relevant, but some entries are abbreviated without complete identifiers/URLs. Add exact citation metadata and map claims on hallucination, safety, robustness and current capabilities to specific sources and sections.

## Pedagogical additions
- Add a worked benchmark-reading example that identifies what a result does and does not establish.
- Add a simple calibration exercise.
- Add a risk-based test matrix: normal, edge, shifted, adversarial and high-impact cases.
- Add a decision tree for accept / verify / abstain / escalate / stop.

## Release decision
The chapter has a strong evidence-first approach and aligned assessments. It is NOT APPROVED until references are fully mapped, project visual/assessment checks are complete, and PDF/EPUB synchronization and reader QA pass.