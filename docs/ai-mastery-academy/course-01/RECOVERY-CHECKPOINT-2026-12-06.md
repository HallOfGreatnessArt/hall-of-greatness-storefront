# Course 01 — Recovery Checkpoint (2026-12-06)

**Project:** AI MASTERY ACADEMY — COURSE 01  
**Book:** مدخل إلى الذكاء الاصطناعي والعالم الذكي  
**Author:** EMAD ALSHAYEB  
**Branch:** `ai-mastery-course01-v2-planning`  
**Purpose:** Preserve a verified recovery baseline before any manuscript reconstruction or new production.

## 1. Verified repository inventory

The complete recursive Git tree for `ai-mastery-course01-v2-planning` was inspected on 2026-12-06 (466 repository files; tree response not truncated).

The Course 01 directory contains:
- the working artifact registry and development log;
- chapter audit/reconciliation records for Chapters 1–10;
- development batches 07–27, including the Chapter 10 professional-practice capstone brief;
- cross-chapter, assessment, source, visual-asset and EPUB-package audit records.

The directory does **not** contain the canonical full-book TXT manuscript or EPUB/PDF/ZIP binaries. The repository-wide tree search also found no Course 01 EPUB, PDF, DOC/DOCX or complete-book TXT file outside that directory. The inspected sibling branches `feat/independent-ebook-course-experience` and `work/ebook-storefront-editorial-redesign-2026-11-27`, as well as `main`, did not reveal those source/binary artifacts.

## 2. Historical artifact evidence — not current file availability

The existing `WORKING-ARTIFACT-REGISTRY.md` records historical inputs and derivatives, including:
- complete Arabic TXT manuscript, previously reported as 697,173 bytes / 421,555 decoded characters;
- supplied V2.0 EPUB, V2.0 working EPUB and 346-page V2.0 PDF;
- V2.9 working EPUB and V2.10 package-repaired EPUB;
- SHA-256 values for the recorded versions.

The registry also says a V2.8 binary existed in an earlier active working environment. These records are useful provenance, but they do not make those files available in the current repository or runtime.

The PR #84 description states that V2.10 was retained in an active working environment at the time of PR creation and that the PR commits audit/change-control records and hashes, not the EPUB binary. Current checks of the branch tree, the repository Actions artifacts (704 artifacts across all pages), and historical commits for the named TXT/V2.10 paths did not recover the course manuscript or those binaries. No matching Course 01 artifact was found in the Actions artifact inventory.

## 3. What must be preserved

Do not delete, overwrite, or merge away:
- `WORKING-ARTIFACT-REGISTRY.md`;
- `DEVELOPMENT-LOG.md`;
- all chapter audit/reconciliation records;
- Batches 18–27 and the earlier development batches;
- PR #84 and its planning branch.

PR #84 remains an internal draft. Do not merge it into `main` or a storefront deployment branch as part of recovery.

## 4. Recovery decision

**Do not restart the book from zero and do not pretend that audit briefs are the full manuscript.**

The next recovery attempt must prioritize locating the actual source bytes from the original production environment or a surviving attachment/export. If those bytes cannot be recovered, use the existing records to build a chapter-by-chapter reconstruction map, explicitly separating:
1. text recoverable verbatim from surviving source material;
2. editorial decisions and corrections documented in the audits;
3. new replacement prose that must be authored because original prose is unavailable.

No original wording may be invented and attributed to the lost manuscript. A reconstructed manuscript must be labelled as a reconstruction until the author reviews it.

## 5. Release safeguards

No EPUB, PDF or customer ZIP may be called final, synchronized, validated or approved for sale until:
- one complete canonical Arabic source exists and is saved in the repository;
- all ten chapters and assessments are present and reviewed;
- the source, EPUB and PDF are generated from the same approved content;
- EPUB structural validation and EPUBCheck are completed;
- actual EPUB-reader and PDF visual checks are completed;
- the customer ZIP is built, opened and verified;
- hashes and file sizes are recorded and the deliverables are provided to the author.

**Current status:** RECOVERY BASELINE SAVED — SOURCE MANUSCRIPT AND CUSTOMER DELIVERABLES NOT YET RECOVERED.  
**This checkpoint is a preservation record, not a claim that the book has been rebuilt or released.**
