# AI MASTERY ACADEMY — COURSE 01
## V2 Development Log & Release Plan

**Project:** مدخل إلى الذكاء الاصطناعي والعالم الذكي  
**Author:** EMAD ALSHAYEB  
**Publisher:** HALL OF GREATNESS  
**Working language:** Arabic  
**Audit date:** 2026-12-05  
**Target release:** V2 — commercial/customer-ready package  
**Status:** AUDIT IN PROGRESS — NOT APPROVED FOR SALE

## 1. Source files inspected

- `AI_Mastery_Academy_Course_01_Complete_Book_AR.txt`
- `AI_MASTERY_ACADEMY_COURSE01_AR_v2.0.epub`
- `AI_MASTERY_ACADEMY_COURSE01_AR_v2.0_WORKING.epub`
- `AI_MASTERY_ACADEMY_COURSE01_AR_v2.0_FINAL_LAYOUT.pdf`
- `AI_MASTERY_ACADEMY_PHASE2_BATCH01_CHAPTER01_IMPLEMENTATION.docx`
- `AI_MASTERY_ACADEMY_COURSE01_AR_v1.3_EDITORIAL_REVIEW.epub`

The course contains ten chapters, from AI fundamentals and history through AI/ML/DL, symbolic and data-driven AI, system operation, data, capabilities and limitations, applications, ethics/governance, and the intelligent-world outlook.

## 2. Evidence-based baseline findings

1. The Phase 2 Batch 01 report confirms that selected Chapter 1 improvements were inserted into the **WORKING** EPUB: a reflowable comparison table, an OECD-definition caveat, an expanded operational lifecycle including review/logging/correction or shutdown, evaluation measures for a hypothetical case, a high-impact-error safeguard, and terminology/grammar corrections.
2. The same report explicitly says Chapter 1 is not yet approved: references have not been checked claim-by-claim; cross-reader visual review is incomplete; assessment questions and answer key have not had an independent pedagogical review; and proposed illustrations remain incomplete. The reported ZIP/XML checks are not equivalent to EPUBCheck or visual QA.
3. The Chapter 1 WORKING XHTML is longer than the corresponding Chapter 1 in the supplied V2.0 EPUB. Therefore the supplied V2.0 EPUB and the WORKING EPUB are not interchangeable release artifacts; changes must be reconciled deliberately.
4. The supplied V2.0 PDF is 346 pages. It must be checked against the exact approved EPUB/source before being declared synchronized.
5. The source manuscript has ten chapters and contains chapter learning outcomes, terminology, exercises/assessments, answer keys, projects, summaries, and references in multiple chapters. These elements require a cross-chapter consistency audit, not just proofreading.
6. No evidence in the inspected materials establishes a completed end-to-end visual review, verified live-link/reference audit, full accessibility check, or final customer ZIP validation.

## 3. V2 improvement plan

### P0 — Release integrity and source control
- Establish one canonical editable source and a controlled chapter-by-chapter change log.
- Reconcile the V2.0 EPUB, WORKING EPUB, PDF, and complete TXT manuscript; never silently overwrite or assume they are identical.
- Freeze approved chapter content before final EPUB/PDF export.
- Record source file hashes, version identifiers, and build outputs for each release candidate.

### P1 — Pedagogical quality across all ten chapters
- Normalize chapter architecture: purpose, measurable learning outcomes, prerequisites, concept explanation, examples, misconception alerts, practical activity/case, knowledge check, answer explanations, summary, glossary, and references.
- Audit alignment between each learning outcome, the teaching content, exercises, answer key, and chapter project.
- Improve assessment quality: varied difficulty, plausible distractors, unambiguous wording, balanced answer distribution, and explanations for correct answers; avoid answer-pattern clues.
- Add a cumulative course capstone that connects technical understanding, data, evaluation, safety, governance, and human oversight.
- Include an instructor/learner progression map and estimated study time only where defensible.

### P2 — Technical accuracy, currency, and evidence
- Verify every citation and URL; map important claims to primary or authoritative sources.
- Label dated facts, current capabilities, forecasts, and hypothetical examples distinctly.
- Review time-sensitive AI material and regulatory statements as of the publication date; do not imply a forecast is a settled fact.
- Standardize Arabic technical terminology and English equivalents in a single course glossary.
- Add a transparent note on the course's scope, intended audience, prerequisites, and limits.

### P3 — Learning design and visual communication
- Create original diagrams for AI/ML/DL relationships, system lifecycle, training vs inference, data lifecycle, evaluation, human oversight, and AI risk governance.
- Use consistent diagram captions, numbering, alt text, and in-text references.
- Add worked examples and compact comparison tables where they improve understanding; avoid decorative visuals that do not teach.
- Review Arabic RTL layout, mixed Arabic/English terms, tables, equations, headings, page breaks, and readability at mobile/tablet/desktop sizes.

### P4 — Production and commercial package
- Build a synchronized, accessible PDF and validated reflowable EPUB from the same approved source.
- Run EPUBCheck and structural validation; inspect rendered pages and EPUB behavior in multiple readers.
- Check PDF fonts, embedding, selectable text, bookmarks/TOC, links, page numbering, margins, metadata, and print quality.
- Produce a customer ZIP containing the final PDF, final EPUB, a concise getting-started/read-me file, version/release notes, and a clearly scoped personal-use license. Add supplementary worksheets only if fully completed and tested.
- Verify ZIP integrity, filenames, file sizes, and that every included file opens correctly. Do not publish draft, working, review, or editorial files to customers.

## 4. Release gates — all must pass

- Content and factual review: PASS
- Citation and link verification: PASS
- Arabic language and terminology consistency: PASS
- Pedagogical assessment and answer-key audit: PASS
- EPUB structural validation including EPUBCheck: PASS
- EPUB visual/device-reader review: PASS
- PDF visual, font, navigation, and print review: PASS
- PDF/EPUB/source synchronization: PASS
- Customer ZIP integrity and contents verification: PASS
- License, metadata, and product description review: PASS

Until every gate is evidenced, status remains **NOT APPROVED FOR SALE**.

## 5. Execution sequence

1. Complete the ten-chapter diagnostic matrix.
2. Approve a single course-wide editorial and pedagogical standard.
3. Improve chapters in controlled batches; after each batch update the log and run structural checks.
4. Conduct whole-course consistency, reference, and assessment audits.
5. Freeze the release source and generate synchronized EPUB/PDF.
6. Complete device/rendering QA and technical validation.
7. Build and test the final customer ZIP.
8. Prepare the commercial listing copy and product metadata only after package approval.

## 6. Change-log protocol

Every development batch must record:
- date, chapter(s), and exact files changed;
- issue and evidence;
- approved change and rationale;
- files produced and their hashes;
- tests run and results;
- unresolved issues and owner/next action;
- status: WORKING / REVIEW / RELEASE CANDIDATE / APPROVED.

No change is considered complete merely because a file was generated. Each batch must be committed to this project branch with a descriptive commit message. Merge to the default branch only after explicit review and approval.


## 7. Batch 18 — Claim-to-source verification register
- Consolidated the ten existing chapter audit records into a course-wide claim/source risk matrix.
- Checked official source identity and scope for OECD/LEGAL/0449 and revisions, NIST AI 600-1, Stanford HAI AI Index 2026, and the European Commission AI Act implementation timeline.
- Recorded source gaps and required actions chapter by chapter, including primary historical sources, technical references, sector evidence, legal jurisdiction and currency.
- Created `BATCH-18-CLAIM-SOURCE-VERIFICATION-REGISTER.md` and updated the working artifact registry.
- Important limitation: this batch did not perform a fresh sentence-by-sentence citation map against the EPUB/TXT/PDF binaries because those source files were not present in the active working filesystem. No claim-level release gate is declared closed.
- Status: INTERNAL QA ONLY — NOT APPROVED FOR SALE.


## 8. Batch 19 — Chapter 2 primary history sources
- Created `BATCH-19-CH02-PRIMARY-HISTORY-SOURCES.md` with bibliographic records and evidence boundaries for Logic Theory Machine, Perceptron, Dartmouth proposal, LISP, AlphaGo, GPT-3 and ChatGPT's 30 November 2022 public introduction.
- Checked primary records / official publication pages and added chronology/attribution safeguards.
- No edits to manuscript binaries; exact claim-to-location mapping remains open pending access to the canonical source files.
- Release remains INTERNAL QA ONLY — NOT APPROVED FOR SALE.


## 9. Batch 20 — Chapter 3 machine-learning technical sources
- Created `BATCH-20-CH03-ML-TECHNICAL-SOURCES.md` with bibliographic records and scope limits for core ML/DL definitions, backpropagation, Transformers, reinforcement learning, generalization and data leakage.
- Checked the author-hosted Mitchell textbook record and used primary/publisher/technical source records for the other listed works; exact manuscript claim mapping remains open.
- No manuscript binary was edited. Status remains INTERNAL QA ONLY — NOT APPROVED FOR SALE.


## 10. Batch 21 — Chapter 4 symbolic and hybrid AI source audit
- Created `BATCH-21-CH04-SYMBOLIC-HYBRID-SOURCES.md` covering DENDRAL, MYCIN, R1/XCON, knowledge representation/inference and neuro-symbolic surveys.
- Used NASA NTRS, AI Magazine/AAAI, PubMed and institutional archival records to identify source scope and evidence limitations.
- Recorded the XCON attribution correction: the 1984 R1 and Beyond article is by Stephen Polit; John McDermott is described as developer of R1/XCON. Also documented why MYCIN certainty factors must not be casually equated with calibrated probabilities.
- No manuscript binary was edited; exact claim mapping remains open pending canonical manuscript access. Status: INTERNAL QA ONLY — NOT APPROVED FOR SALE.


## 11. Project decision — streamlined QA and faster delivery
- On 2026-12-05, the project owner directed that source-to-claim matching be shortened and kept proportionate: this is a professional educational course, not a peer-reviewed academic reference work.
- New operating rule: verify essential sources and correct obvious factual/date/attribution errors; no exhaustive claim-by-claim citation mapping.
- Shift effort to learning value, practical application, examples, exercises, assessments, language/editing, consistency, layout, EPUB/PDF integrity and final buyer ZIP.
- Execute integrated chapter passes and minimize standalone research/report cycles. Keep concise source notes and record meaningful changes.
- This streamlining does not authorize unsupported claims or waive final content, technical, rendering and package checks.


## 12. Batch 22 — Chapter 5 practical AI system architecture
- Added `BATCH-22-CH05-AI-SYSTEM-ARCHITECTURE.md` as a streamlined educational development brief.
- Focus: AI application layers, request lifecycle, RAG workflow, bounded tool use/agents, operational monitoring, security, permissions and human approval.
- Added a customer-support case exercise and a compact set of suggested diagrams/glossary terms.
- Followed the project owner's streamlined QA decision: concise source notes and essential accuracy checks, not exhaustive claim-by-claim academic mapping.
- No manuscript binary edited; integration into canonical editable source remains pending. Release status unchanged.


## 13. Batch 23 — Chapter 6 generative AI and LLMs
- Created `BATCH-23-CH06-GENERATIVE-AI-LLMS.md` as a practical development brief.
- Topics: generative AI and LLMs, tokenization/context windows, reusable six-part prompt structure, multimodal workflows, hallucinations and verification.
- Added prompt-improvement, claim-verification and multimodal exercises plus a learner mini-project.
- Source notes reference current OpenAI documentation and NIST AI 600-1; model-specific limits are intentionally not hardcoded.
- No canonical manuscript binary edited. Integration and one focused editorial pass remain pending. Release status unchanged.


## 14. Batch 24 — Chapter 7 AI applications in life and work
- Created `BATCH-24-CH07-AI-APPLICATIONS-WORK-LIFE.md` as a practical educational chapter brief.
- Covers education, healthcare, business, industry, media and public services, with clear limits and human-accountability safeguards.
- Added a six-dimension use-case selection framework, ten-step pilot method, three fictional case studies and exercises.
- Sources include UNESCO education guidance, WHO health AI ethics, NIST AI 600-1, OECD AI Principles and ILO analysis of generative AI and jobs.
- Followed streamlined QA policy. No canonical manuscript binary edited; integration remains pending. Release status unchanged.


## 15. Batch 25 — Chapter 8 AI ethics, governance and risk
- Created `BATCH-25-CH08-AI-ETHICS-GOVERNANCE-RISK.md` as a practical educational chapter brief.
- Covers privacy, fairness/bias, transparency/explainability, accountability, meaningful human oversight, security and lifecycle risk.
- Added a seven-step AI governance checklist, fictional recruitment-screening scenario and classroom exercises.
- Source notes reference NIST AI RMF and GenAI Profile, OECD AI Principles, UNESCO Recommendation and European Commission AI Act page; legal obligations are explicitly jurisdiction- and date-dependent.
- No canonical manuscript binary edited. Integration and focused editorial review remain pending; release status unchanged.


## 16. Batch 26 — Chapter 9 future of AI
- Created `BATCH-26-CH09-FUTURE-OF-AI.md` as a practical chapter development brief.
- Covers multimodal systems, bounded agents, robotics, task transformation, future skills and economic/social/environmental implications.
- Added three illustrative scenarios, a personal AI-readiness plan and discussion questions.
- Source notes reference ILO, OECD, Stanford AI Index, IEA and NIST; projections are clearly labelled uncertain.
- No canonical manuscript binary edited. Integration and focused editorial review remain pending; release status unchanged.


## Batch 27 — Chapter 10 professional AI practice capstone
**Date:** 2026-12-06  
**Status:** Development brief saved to GitHub; canonical manuscript integration pending.

Created `BATCH-27-CH10-PROFESSIONAL-AI-PRACTICE-CAPSTONE.md` as the practical culmination of Course 01. The chapter covers choosing tools, a flexible six-part prompt framework, a repeatable professional workflow, fact-checking, privacy and security, least-privilege permissions, human approval for consequential actions, outcome measurement, a 100-point integrated capstone rubric, and a 30-day learner action plan.

The rubric arithmetic is 100 points. Exercises can use simulated or anonymized cases and do not require paid tools. This batch is a saved development brief, not an assertion that the canonical EPUB/PDF has been updated. Release remains **NOT APPROVED FOR SALE** until integration and final production QA.


## Canonical integration checkpoint — 2026-12-06
- Rechecked PR #84: open, draft, mergeable; head branch `ai-mastery-course01-v2-planning`; it remains internal development work and must not be merged into the storefront deployment branch.
- Rechecked the repository registry and PR description: GitHub contains the audit/change-control records and artifact hashes, but the EPUB binary is not committed as a repository asset.
- Checked the active working filesystem and Library for the named V2.10 EPUB and complete Arabic TXT master; neither was available for this session.
- Therefore no canonical manuscript merge or EPUB/PDF rebuild is claimed in this checkpoint.
- Next required input: upload the latest `AI_MASTERY_ACADEMY_COURSE01_AR_v2.10_WORKING_EPUB_PACKAGE_REPAIR.epub` only. Use it as the current working package for controlled integration of the saved chapter briefs, then regenerate and validate synchronized EPUB/PDF outputs. The older PDF is not needed at this stage.
