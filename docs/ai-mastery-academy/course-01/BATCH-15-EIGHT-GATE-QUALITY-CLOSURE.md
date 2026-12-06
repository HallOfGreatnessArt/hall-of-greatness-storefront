# Batch 15 — Course 01 V2 Full-Book Quality Closure Workplan and Verification Record

**Date:** 2026-12-05  
**Audited input:** `AI_MASTERY_ACADEMY_COURSE01_AR_v2.10_WORKING_EPUB_PACKAGE_REPAIR.epub`  
**Audited SHA-256:** `5b98d085953feb5333454e43090d469dc28fce06409d7cb3ffaacaa510bc9eca`  
**Status:** Full-book audit pass completed at package/inventory level; editorial and commercial release gates remain open.

## Executive decision
Do not declare Course 01 V2 commercially complete yet. The available source set contains three different editorial generations: V2.9/V2.10 EPUB, V2.0 final-layout PDF, and an earlier TXT manuscript identifying itself as v0.1. They cannot safely be concatenated or treated as synchronized equivalents. A canonical-source reconciliation is mandatory before final PDF/EPUB and customer ZIP generation.

## Eight-gate closure matrix

| # | Gate | Work completed in this pass | Remaining evidence required | Status |
|---|---|---|---|---|
| 1 | Canonical Arabic source | Inspected current V2.10 EPUB, complete TXT and supplied V2.0 PDF; confirmed generation drift | Editorially reconcile TXT-only assessment blocks in Chapters 3–5 and approve one source-of-truth manuscript | OPEN |
| 2 | XHTML structure and navigation | Audited semantic heading inventory across all ten chapters; confirmed severe Chapter 7 heading deficit | Restructure Chapter 7 body into semantic headings and meaningful paragraphs/lists; normalize genuine section headings in Chapters 1–2; test TOC/reading order | OPEN |
| 3 | Assessment and answer-key integrity | Confirmed assessment/key sections are present in the chapter package inventory | Human item-by-item verification of every question, option, key, short-answer rubric and scoring total; no automated presence check is sufficient | OPEN |
| 4 | Scientific claims and references | Confirmed reference sections in all ten chapter files; prior chapter audits remain linked in registry | Claim-to-source matrix; verify bibliographic completeness, exact claim support, publication metadata, DOI/official URLs and current legal claims | OPEN |
| 5 | Figures, tables and accessibility | Counted embedded media and tables; verified package references and existing figure alt text in V2.10 | Review every figure/table against learning objectives; add only justified visuals; inspect contrast, labels, table headers, captions and RTL reading order | OPEN |
| 6 | Synchronized EPUB/PDF production | Established that PDF is older V2.0 and not a synchronized V2.9/V2.10 counterpart | Generate both formats from the approved canonical source; verify page breaks, fonts, hyperlinks, TOC and Arabic shaping | OPEN |
| 7 | Technical and visual validation | Re-ran ZIP/OPF/manifest/spine/XML structural checks on V2.10 | Run official EPUBCheck; render EPUB on multiple readers/screen sizes; inspect complete final PDF visually; log defects and retest | OPEN |
| 8 | Customer ZIP and release control | Defined release gates and retained version lineage; customer package not built | Build ZIP only from approved final EPUB/PDF plus buyer guide/license/support files; inspect archive contents, checksums and extraction test | NOT STARTED |

## V2.10 structural verification
- SHA-256: `5b98d085953feb5333454e43090d469dc28fce06409d7cb3ffaacaa510bc9eca`.
- ZIP integrity test: PASS.
- EPUB `mimetype` is first and stored without compression: PASS.
- Manifest entries: 18.
- Manifest IDs unique: PASS.
- Manifest targets missing: 0.
- Spine entries resolve: PASS.
- Chapter XHTML files parsed: 10/10.
- Two embedded PNG figures retained; alt text present.
- Package contains 21 ZIP entries.

This is a package-structure check only. It is not a substitute for EPUBCheck, accessibility conformance or reader rendering QA.

## Chapter-level semantic structure inventory
Counts are semantic XHTML headings in the current V2.10 package (h1–h6). The count is not a measure of chapter quality, but it reveals navigation defects.

| Chapter | Heading count | h2–h6 count | Approx. extracted characters | Tables | Embedded images |
|---|---:|---:|---:|---:|---:|
| 1 | 5 | 4 | 35,355 | 1 | 0 |
| 2 | 6 | 5 | 42,352 | 0 | 0 |
| 3 | 25 | 24 | 38,045 | 0 | 1 |
| 4 | 23 | 22 | 32,573 | 0 | 0 |
| 5 | 26 | 25 | 34,932 | 0 | 1 |
| 6 | 26 | 25 | 35,883 | 0 | 0 |
| 7 | 2 | 1 | 34,532 | 0 | 0 |
| 8 | 27 | 26 | 40,093 | 1 | 0 |
| 9 | 28 | 27 | 48,860 | 0 | 0 |
| 10 | 34 | 33 | 53,327 | 0 | 0 |

Chapter 7 is a clear structural outlier: its body contains many numbered sections, exercises and assessment components, but only one h2 beyond the chapter h1. A heading-repair pass must be based on editorial identification of actual section boundaries; do not blindly convert every ordered list to headings.

## Cross-format reconciliation
- The TXT is an earlier v0.1 manuscript, not the current approved source.
- The supplied final-layout PDF is V2.0 and predates the V2.9/V2.10 EPUB enhancements.
- TXT-only standalone assessment blocks exist after Chapters 3–5 and need comparison against the in-chapter assessments and keys.
- Do not copy the older PDF's text over newer EPUB material. Use it only as a historical design/layout reference unless a specific source correction is approved.

## Non-negotiable editorial safeguards
1. Do not invent sources, DOI values, statistics, case-study outcomes or regulatory interpretations.
2. Preserve valid authorial material unless a documented reason supports change.
3. Every answer-key change must cite the question/item and explain the correction.
4. Every claim correction must identify the source and the exact supported proposition.
5. Any content that cannot be verified remains flagged for author/editor decision.
6. Do not mark EPUBCheck, accessibility or visual QA as passed until the corresponding tool/test has actually been run.

## Next execution sequence
1. Build a question-by-question assessment reconciliation workbook from the canonical EPUB and TXT differences.
2. Restructure Chapter 7 XHTML and normalize Chapters 1–2 headings, preserving all prose and IDs where possible.
3. Create claim-to-source matrices for Chapters 1–10 and verify primary/official sources.
4. Complete a visual asset and table accessibility checklist.
5. Produce a single approved Arabic master manuscript, then regenerate synchronized EPUB/PDF.
6. Run EPUBCheck and reader/device QA; inspect all final PDF pages.
7. Build and verify the customer ZIP only after all prior gates are signed off.

**Release status: INTERNAL QA ONLY — NOT APPROVED FOR SALE.**
