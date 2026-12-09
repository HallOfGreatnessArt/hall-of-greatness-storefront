# Course 01 — Cross-Chapter Consistency Review (Baseline Correction)

**Date:** 2026-12-05  
**Artifact reviewed:** `AI_MASTERY_ACADEMY_COURSE01_AR_v2.2_WORKING_ARABIC_FIGURES.epub`  
**Status:** Diagnostic only — not a release approval.

## 1. Correction to automated heading checks

The initial automated scan used exact heading phrases and produced false negatives for Chapters 1 and 2. Direct inspection confirms:
- Chapter 1 has a multiple-choice section labelled `أسئلة اختيار من متعدد`, an activity (not labelled as a formal lab), a mini-project `1.14 مشروع مصغر`, a summary, a section labelled `مصطلحات الفصل`, and references.
- Chapter 2 has a multiple-choice section, a historical matching activity, a mini-project `2.22 المشروع المصغر`, a summary, a section labelled `مصطلحات الفصل`, and references.
- Chapters 3–10 use more standardized labels such as `المشروع التطبيقي`, `المعجم العلمي`, and chapter-specific test headings.
- Chapter 9 uses `الملخص العلمي للفصل`, not the exact string `ملخص الفصل`; its summary is present.

Therefore, the earlier matrix entries that described the Chapter 1/2 project as absent and Chapter 9's summary as missing must not be interpreted literally. The underlying project/activity/summary components exist, but their labels and architecture differ.

## 2. Cross-chapter structure snapshot

| Chapter | Learning outcomes | Case/example | Practical activity/lab | MCQ | T/F | Short answers | Answer key | Project | Summary | Glossary/terms | References |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 | Yes | Yes | Activity | Yes | Yes | Yes | Yes | Mini-project | Yes | Chapter terms | Yes |
| 02 | Yes | Yes | Historical matching/activity | Yes | Yes | Yes | Yes | Mini-project | Yes | Chapter terms | Yes |
| 03 | Yes | Yes | Lab + conceptual code exercise | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes |
| 04 | Yes | Yes | Lab | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes |
| 05 | Yes | Yes | Architecture lab | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes |
| 06 | Yes | Yes | Data-quality lab | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes |
| 07 | Yes | Yes | Conceptual lab/activity | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes |
| 08 | Yes | Yes | Applied lab | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes |
| 09 | Yes | Yes | Applied lab | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes |
| 10 | Yes | Yes | Smart-world design lab | Yes | Yes | Yes | Yes | Final capstone | Yes | Yes | Yes |

This table records the presence of components, not their quality or sufficiency.

## 3. Main consistency opportunities

1. **Label normalization:** Use consistent labels for learning outcomes, case study, activity/lab, assessment, answer key, project, summary, glossary and references. Where Chapters 1–2 intentionally use different labels, keep a clear equivalent rather than forcing identical numbering.
2. **Project progression:** Preserve the progression from short mini-projects in Chapters 1–2 to larger applied projects in Chapters 3–9 and a final capstone in Chapter 10. Do not make all projects equally long.
3. **Activity vs lab distinction:** Identify conceptual activities, paper-based labs and code exercises distinctly. Do not label an unexecuted code sample as a performed experiment.
4. **Assessment blueprint:** Map each question to one or more learning outcomes and a difficulty level. Ensure balanced answer-position distribution without changing correctness.
5. **Rubric standard:** Use consistent performance levels and confirm each rubric totals 100. Where a project uses a different scale, explain it.
6. **Glossary consistency:** Chapters 1–2 use `مصطلحات الفصل`; later chapters use `المعجم العلمي`. Choose one Arabic label and apply it across all ten chapters, preserving all useful terms.
7. **Summary naming:** Normalize `ملخص الفصل`, `الملخص العلمي للفصل`, and the final course conclusion while preserving the distinct role of Chapter 10's overall synthesis.
8. **References:** Standardize citation style, complete bibliographic metadata, stable links/DOIs and claim-level in-text citations.
9. **Figure policy:** All figures should have a number, caption, meaningful alt text, and an in-text reference. No text placeholder should masquerade as an illustration.
10. **Course navigation:** Ensure TOC labels match chapter headings and all internal links resolve in both EPUB and PDF.

## 4. Release implication

The course is structurally comprehensive: all ten chapters contain core teaching, assessment and reference components. The main issue is not a lack of chapters or tests; it is uneven naming, depth, evidence mapping, practical validation and visual consistency.

The current V2.2 remains a WORKING derivative. No chapter or customer package is approved for sale until the content, evidence, rendering and synchronized export gates pass.
