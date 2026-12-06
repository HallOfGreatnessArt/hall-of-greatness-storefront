# AI MASTERY ACADEMY — COURSE 01
## V2 Chapter Audit Matrix — Baseline 01

**Author:** EMAD ALSHAYEB  
**Publisher:** HALL OF GREATNESS  
**Audit date:** 2026-12-05  
**Branch:** `ai-mastery-course01-v2-planning`  
**Status:** Baseline audit — no chapter is commercially approved by this matrix.

## 1. Audit scope and source hierarchy

Files examined directly:
- `AI_MASTERY_ACADEMY_COURSE01_AR_v2.0.epub`
- `AI_MASTERY_ACADEMY_COURSE01_AR_v2.0_WORKING.epub`
- `AI_MASTERY_ACADEMY_COURSE01_AR_v2.0_FINAL_LAYOUT.pdf`
- `AI_Mastery_Academy_Course_01_Complete_Book_AR.txt`
- `AI_MASTERY_ACADEMY_PHASE2_BATCH01_CHAPTER01_IMPLEMENTATION.docx`

The V2.0 EPUB is used here as the **provisional structural baseline**, not as a final approved master. The WORKING EPUB is a development artifact. The PDF is a separate layout artifact and is not synchronized with the Chapter 1 WORKING edits. The TXT contains duplicate draft blocks for Chapters 3, 4, and 5 and must not be treated as an unfiltered canonical source.

## 2. Verified technical baseline

| Artifact | Verified observation | Status |
|---|---|---|
| V2.0 EPUB | 10 chapter XHTML files; approx. 58,226 whitespace-separated tokens across chapters; ZIP integrity PASS; EPUB mimetype is first and uncompressed; XML/XHTML parsing PASS | Structural checks only |
| V2.0 WORKING EPUB | Same 10-chapter structure; ZIP integrity PASS; XML/XHTML parsing PASS | Working artifact |
| V2.0 PDF | 346 pages; title/author/subject metadata present | Visual and synchronization review pending |
| Chapter 1 report | Explicitly states that references, visual reader review, independent assessment review, and proposed illustrations remain incomplete | Not approved |
| TXT manuscript | 9,216 extracted lines; duplicate draft sections headed Chapter 3, Chapter 4, and Chapter 5 occur after the principal chapter sections | Source reconciliation required |

These checks do not replace EPUBCheck, cross-reader rendering, PDF visual QA, or editorial approval.

## 3. Chapter-by-chapter diagnostic matrix

Word counts below are approximate whitespace-separated counts extracted from the V2.0 EPUB chapter XHTML; they are diagnostic indicators, not quality scores.

| Chapter | Scope in the supplied course | Approx. words | Confirmed structural elements | Priority audit focus |
|---|---|---:|---|---|
| 01 — ما الذكاء الاصطناعي؟ | Definitions, OECD framing, system properties, traditional software comparison, human intelligence, AI levels, system lifecycle, case study and review | 5,299 (WORKING: 5,654) | Chapter map, learning outcomes, summary, MCQ, true/false, short questions, answer key, references | P0: reconcile WORKING and PDF; remove duplicate methodological warning in WORKING; complete claim-to-source audit; independently review answer key; create/approve proposed figures; verify case-study measures and safeguard language |
| 02 — رحلة تطور الذكاء الاصطناعي | Intellectual roots, historical milestones, research schools, periods of progress and setbacks, modern wave | 6,425 | Chapter map, learning outcomes, summary, MCQ, true/false, short questions, answer key, references | P1: verify chronology and primary historical sources; distinguish proposal/publication/event dates; test timeline consistency; strengthen comparison of milestones and historical causation |
| 03 — العلاقة بين AI وML وDL | Concept hierarchy, ML types, neural networks/deep learning, training, inference, evaluation, generative AI/LLMs, technology selection | 5,767 | Chapter map, learning outcomes, summary, MCQ, true/false, short questions, answer key, project, references | P1: verify conceptual boundaries and examples; restore/resolve the diagram caption present in V2.0 but absent from WORKING; inspect all illustrations; align definitions with glossary |
| 04 — الذكاء الرمزي والذكاء القائم على البيانات | Symbolic AI, knowledge representation, logic/inference, expert systems, data-driven learning, hybrid AI | 4,845 | Chapter map, learning outcomes, summary, MCQ, true/false, short questions, answer key, project, references | P1: check historical and technical claims; improve side-by-side decision criteria; ensure hybrid systems are presented without implying guaranteed superiority; audit cited expert-system examples |
| 05 — كيف تعمل أنظمة الذكاء الاصطناعي؟ | System components, data flow, model development/training, loss/backpropagation/optimization, inference, applications, agents, deployment/monitoring | 5,023 | Chapter map, learning outcomes, summary, MCQ, true/false, short questions, answer key, project, references | P1: restore/resolve lifecycle diagram caption present in V2.0 but absent from WORKING; verify technical sequence and terminology; distinguish model, application, and full system; assess coverage of agents and monitoring |
| 06 — البيانات ودورها في بناء الذكاء الاصطناعي | Data types/sources/quality, preparation, labels, bias, privacy, training/validation/test, leakage and monitoring | 5,376 | Chapter map, learning outcomes, summary, MCQ, true/false, short questions, answer key, project, references | P1: validate data-splitting and leakage explanations; ensure examples avoid accidental leakage; distinguish anonymization and pseudonymization; strengthen data provenance and rights |
| 07 — قدرات الذكاء الاصطناعي وحدوده | Current capabilities, reliability, hallucinations, generalization, limitations and appropriate reliance | 5,310 | Chapter map, learning outcomes, summary, MCQ, true/false, short questions, answer key, project, references | P1: date capability claims; separate demonstrated performance from broad intelligence claims; add calibration/uncertainty and failure analysis where needed; verify examples are not overstated |
| 08 — تطبيقات الذكاء الاصطناعي في العالم الحقيقي | Sector applications and evaluating practical value, risks, and suitability | 5,577 | Chapter map, learning outcomes, summary, MCQ, true/false, short questions, answer key, project, references | P1: check each sector example against reliable evidence; distinguish deployed systems from illustrative use cases; add measurable success criteria and domain-specific human oversight |
| 09 — الإنسان والذكاء الاصطناعي: المسؤولية والثقة والأخلاق | Human rights, accountability, fairness, privacy, transparency, trust, safety, security, oversight, work, deepfakes, agents, governance and impact | 7,120 | Chapter map, learning outcomes, MCQ, true/false, short questions, answer key, project, references | P0/P1: verify legal and policy statements by jurisdiction and date; review risk/governance framework references; confirm chapter closing/synthesis structure; check assessment coverage across ethics and governance themes |
| 10 — نحو العالم الذكي ومستقبل الذكاء الاصطناعي | Intelligent-world outlook, agents/autonomy, connected systems, social/economic/work/education implications and future directions | 7,484 | Chapter map, learning outcomes, summary, MCQ, true/false, short questions, answer key, project, references | P1: label forecasts and scenarios clearly; distinguish current capabilities from projections; verify future-work claims; ensure final chapter integrates prior learning and provides a coherent course conclusion |

## 4. Cross-course findings requiring action

### P0 — Release-blocking
1. **Artifact synchronization failure:** The PDF text matches the original V2.0 chapter content for the checked Chapter 1 markers (including `Adaptiveness` and the earlier figure caption), and does not contain the Chapter 1 WORKING additions (including the OECD methodological warning and the expanded comparison table). The PDF therefore does not reflect the WORKING chapter edits.
2. **Duplicate warning in Chapter 1 WORKING:** The OECD methodological warning appears twice consecutively in the extracted Chapter 1 text. Retain one approved instance.
3. **Source manuscript duplication:** The complete TXT includes additional draft blocks for Chapters 3, 4, and 5 after the main chapter sections. Identify and label the authoritative text before using the TXT as a production source.
4. **Unfinished Chapter 1 approvals:** Per the implementation report, claim-by-claim reference review, full visual reader review, independent assessment review, and remaining proposed illustrations have not been completed.

### P1 — Course quality
5. **Illustration handling:** V2.0 includes descriptive figure placeholders in Chapters 3 and 5; WORKING omits those captions. Confirm whether the actual diagrams exist in any approved source. If not, create original instructional diagrams and replace placeholders with real figures, captions, alt text, and in-text references.
6. **Pedagogical consistency:** All ten chapters contain learning outcomes and assessment components, but project formatting is not uniform: Chapters 1 and 2 do not show the same separately labelled project component found in Chapters 3–10. Decide whether to standardize a project in every chapter or clearly distinguish chapter activities from formal projects.
7. **Chapter 9 closing structure:** The automated text-marker check did not find the exact heading `ملخص الفصل` in Chapter 9. This is a heading/structure review flag only; it does not prove that a synthesis is absent.
8. **Course-wide assessment:** Audit answer keys against questions, ambiguity, distractor quality, difficulty progression, and learning-outcome coverage across all ten chapters.
9. **Glossary and terminology:** Normalize Arabic/English technical terms, capitalization, transliteration, and recurring translations across all chapters.
10. **References:** Check every in-text citation against a complete bibliography entry, validate bibliographic details and URLs, and ensure the source supports the claim actually made.

## 5. Standardized V2 chapter acceptance checklist

For each chapter, record PASS / FIX / NOT APPLICABLE for:
- Accuracy and evidence for substantive claims.
- Measurable learning outcomes aligned to content and assessment.
- Clear conceptual sequence and prerequisite knowledge.
- Worked examples and practical activities with stated assumptions.
- Misconception/failure-mode warnings where relevant.
- MCQ, true/false, short-answer and analytical assessment quality.
- Correct answer key with explanations or grading guidance.
- Chapter synthesis and key-term review.
- Verified in-text citations and bibliography entries.
- Original diagrams/tables with captions, alt text, and references.
- Arabic language, RTL layout, and English-term consistency.
- EPUB and PDF rendering and navigation.

A chapter is not marked APPROVED until every applicable item is evidenced and the chapter's final EPUB/PDF outputs are synchronized.

## 6. Next controlled action

**Batch 02 — Chapter 1 reconciliation and approval**:
1. Compare the Chapter 1 source, V2.0 EPUB, WORKING EPUB, and PDF.
2. Remove the duplicate OECD warning in WORKING.
3. Decide which Chapter 1 additions are accepted; preserve the comparison table, lifecycle controls, evaluation measures, and high-impact safeguard only after editorial review.
4. Verify every Chapter 1 citation and answer key.
5. create/approve the remaining Chapter 1 instructional figures.
6. Build a single corrected Chapter 1 source, then regenerate both EPUB and PDF from it.
7. Run EPUBCheck, XML/ZIP validation, rendered-reader inspection, PDF visual review, and synchronization checks.
8. Record evidence and commit before proceeding to Chapter 2.

**Current release decision:** Course V2 is still a development project. No PDF, EPUB, or ZIP from the supplied files is approved for commercial sale.


## 7. Follow-up corrections from Batch 04–05A

- The Chapter 9 summary flag above was a false positive: its actual heading is `الملخص العلمي للفصل`. Chapter 9 does have a closing summary.
- The two figures in V2.0 EPUB were confirmed as real embedded SVG assets and were absent from V2.0 WORKING. The current V2.2 working derivative restores Arabic-first PNG figures in Chapters 3 and 5, with captions and alt text.
- The Chapter 3 figure is an AI ⊃ ML ⊃ DL conceptual hierarchy. The Chapter 5 figure is an Arabic lifecycle flow with goal/risk definition, data preparation, training/configuration, evaluation, deployment/inference, monitoring, and human review.
- These restored figures pass package inclusion/reference checks and were visually inspected as standalone PNGs. Reader-application testing remains open.
