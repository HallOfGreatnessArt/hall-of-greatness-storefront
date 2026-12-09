# Course 01 — Full-Book Quality Assurance Audit (Batch 14)

**Audit date:** 2026-12-05  
**Primary inspected artifact:** `AI_MASTERY_ACADEMY_COURSE01_AR_v2.9_WORKING_CH10_SCENARIO_PLANNING.epub`  
**Package-repaired derivative:** `AI_MASTERY_ACADEMY_COURSE01_AR_v2.10_WORKING_EPUB_PACKAGE_REPAIR.epub`  
**V2.10 SHA-256:** `5b98d085953feb5333454e43090d469dc28fce06409d7cb3ffaacaa510bc9eca`  
**V2.10 size:** 535,141 bytes  
**Status:** STRUCTURAL PACKAGE REPAIR APPLIED; FULL COMMERCIAL QA NOT YET PASSED.

## 1. Source files inspected
- V2.9 working EPUB (10 chapter XHTML files, intro, cover, navigation, CSS, two embedded Arabic PNG figures and two embedded fonts).
- `AI_Mastery_Academy_Course_01_Complete_Book_AR.txt` (source manuscript; file size 697,173 bytes; decoded content 421,555 characters).
- `AI_MASTERY_ACADEMY_COURSE01_AR_v2.0_FINAL_LAYOUT.pdf` (346 pages; older V2.0 layout).

These are not equivalent versions. The TXT manuscript identifies itself as an earlier Arabic draft (v0.1); the PDF is V2.0; the EPUB is V2.9. The PDF must not be treated as the final-layout counterpart of V2.9.

## 2. Package defects found and repaired in V2.10
The V2.9 OPF manifest contained two entries pointing to SVG files absent from the EPUB archive. It also reused the same manifest IDs for SVG and PNG variants of both figures. This created unresolved manifest targets and duplicate IDs.

V2.10 package repair:
- Removed the two absent SVG manifest entries; the actual embedded PNG figures remain.
- Assigned unique IDs to the two PNG manifest entries.
- Updated the EPUB modified timestamp.
- Rebuilt the ZIP with `mimetype` first and uncompressed.

### Revalidation of V2.10
- ZIP test: PASS.
- `mimetype` first and stored: PASS.
- Manifest entries: 18.
- Manifest IDs unique: PASS.
- Manifest targets missing: 0.
- Spine entries: 12; unresolved spine IDs: 0.
- XML/XHTML/OPF/SVG documents parsed: PASS.
- Two PNG figures retained; both have Arabic alternative text.
- SHA-256: `5b98d085953feb5333454e43090d469dc28fce06409d7cb3ffaacaa510bc9eca`.

**Important:** This is a package-level repair and does not substitute for the official EPUBCheck validator or real reader/device rendering tests.

## 3. Chapter-by-chapter inventory
The following word counts are extracted from the current V2.9 chapter XHTML files and are approximate because Arabic tokenization varies.

| Chapter | Approx. words | Assessment key | Glossary | References | Structural note |
|---|---:|---|---|---|---|
| 1 | 5,595 | Present | Present | Present | 4 h2 headings; many numbered section titles remain paragraph elements |
| 2 | 6,594 | Present | Present | Present | 5 h2 headings; most numbered section titles remain paragraph elements |
| 3 | 5,981 | Present | Present | Present | 22 h2; one embedded figure |
| 4 | 5,002 | Present | Present | Present | 21 h2 |
| 5 | 5,328 | Present | Present | Present | 23 h2; one embedded figure |
| 6 | 5,612 | Present | Present | Present | 25 h2 |
| 7 | 5,488 | Present | Present | Present | Only 1 h2 after chapter title; most content is nested in long ordered-list structures |
| 8 | 5,992 | Present | Present | Present | 26 h2; one table |
| 9 | 7,545 | Present | Present | Present | 27 h2 |
| 10 | 7,882 | Present | Present | Present | 33 h2 |

All ten chapters contain an assessment and answer-key material, glossary content and references. The first two chapters use their own introductory/project labels, so simplistic exact-label matching must not be interpreted as missing pedagogy.

## 4. Cross-version reconciliation findings
- The TXT manuscript contains additional standalone assessment blocks for Chapters 3, 4 and 5 after the corresponding chapter content. These need editorial reconciliation against the in-chapter assessments and answer keys; they must not be silently appended or discarded.
- The supplied PDF is V2.0 and predates later EPUB changes. Search checks confirmed that it lacks some later additions present in the EPUB, including the DENDRAL 1965 clarification, the Chapter 3 confusion-matrix worked example, MCAR/MAR/MNAR additions in Chapter 6, and Chapter 10 scenario-planning refinements.
- Therefore the PDF must be regenerated from the approved canonical source after content reconciliation, not patched independently.

## 5. Pedagogical and accessibility findings
### High priority
1. Chapter 7 heading structure is defective: only the chapter title and introductory heading are semantic headings, while the chapter body, assessment and answer-key content are represented through deeply nested ordered-list structures. This harms navigation, accessibility and potentially reading-order interpretation. It requires a deliberate XHTML restructuring pass.
2. Chapters 1 and 2 have numerous numbered section titles represented as paragraphs rather than semantic headings. Convert genuine section titles to correctly nested headings while preserving ordinary numbered examples and list items.
3. Assessment answer keys in all chapters need an item-by-item verification against the actual questions, including multiple-choice options, true/false statements and short-answer rubrics. Presence of an answer key alone is not proof of correctness.
4. Chapter projects and scoring rubrics need a cross-chapter consistency review: deliverables, grading totals, criteria coverage and success conditions.

### Medium priority
5. The body chapters contain no clickable external reference links. Bibliographic entries are present as text, but DOI/official-source links should be added where stable and verified.
6. Only two instructional figures are embedded in the current EPUB. Confirm against each chapter's learning objectives whether further diagrams/tables are genuinely needed; do not add decorative visuals merely to increase count.
7. Confirm table accessibility and small-screen reflow for the two existing tables.
8. Review Arabic typography, mixed RTL/LTR technical terms, numbering, punctuation, line breaks and font rendering on actual reading applications.

## 6. Release-gate status
| Gate | Status |
|---|---|
| ZIP integrity and OPF manifest consistency | PASS in V2.10 |
| XML/XHTML parsing | PASS in V2.10 |
| Image alt text for the two embedded figures | PASS |
| Official EPUBCheck | NOT RUN / REQUIRED |
| Reader/device rendering QA | NOT RUN / REQUIRED |
| Chapter 7 XHTML semantic restructuring | OPEN / BLOCKER |
| Chapters 1–2 semantic heading normalization | OPEN |
| Full answer-key verification | OPEN |
| Project/rubric consistency audit | OPEN |
| Claim-level source verification across all chapters | OPEN |
| TXT assessment-block reconciliation (Chapters 3–5) | OPEN |
| PDF regeneration from canonical source | OPEN |
| Complete PDF visual review | OPEN |
| Customer ZIP build and archive verification | NOT STARTED |

## 7. Next controlled sequence
1. Preserve V2.9 unchanged and retain V2.10 as the package-repaired derivative.
2. Create one canonical Arabic source by reconciling the TXT, V2.9 EPUB and the older PDF only as a historical layout reference.
3. Restructure Chapter 7 XHTML and normalize heading semantics in Chapters 1–2.
4. Perform answer-key, project-rubric and assessment consistency checks across all ten chapters.
5. Complete claim-to-source mapping and verify official/primary references.
6. Regenerate synchronized EPUB and PDF from the canonical source.
7. Run EPUBCheck, real-reader/device QA and full PDF visual review.
8. Build the customer ZIP only after every release gate passes.

**Commercial decision:** V2.10 is a repaired internal working package, not an approved commercial edition. Do not publish or sell it yet.
