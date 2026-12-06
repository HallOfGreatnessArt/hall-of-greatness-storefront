# Course 01 — Chapter Reconstruction Map
**Date:** 2026-12-06  
**Branch:** `ai-mastery-course01-v2-planning`  
**Purpose:** Convert surviving audit records and development briefs into a controlled, chapter-by-chapter recovery plan without misrepresenting them as the missing manuscript.

## 1. Evidence baseline

The Batch 14 audit records a ten-chapter V2.9 EPUB with approximately 5,000–7,900 words per chapter, assessments, answer-key material, glossaries and references. It also records a complete Arabic TXT draft of 421,555 decoded characters (v0.1) and an older 346-page PDF (V2.0). Their bytes are not present in the current repository tree or active working session, and the later V2.10 EPUB is recorded by hash only.

Therefore:
- The chapter word counts below describe the historical audited EPUB, not currently recovered text.
- Chapter audits and Batch 22–27 briefs are surviving editorial evidence, not substitute chapter manuscripts.
- No missing prose is represented as recovered verbatim.
- The existing chapter order and ten-chapter structure are retained unless the original source later proves otherwise.

## 2. Chapter-by-chapter recovery map

| Chapter | Historical V2.9 approximate length | Surviving evidence | Reconstruction focus | Priority |
|---|---:|---|---|---|
| 01 | 5,595 words | Reconciliation Batch 02; editorial refinement Batch 03; references/assessment audit; V2.1 changelog | Recover original introductory foundations and learning path; preserve reconciled content; normalize semantic headings; recheck assessment and answer guide | High |
| 02 | 6,594 words | Historical references/assessment audits; Batch 19 primary-history source set; Batch 07 historical enhancement | Preserve historical narrative and chronology; correct attribution/date issues; integrate verified primary-history material; reconcile assessments | High |
| 03 | 5,981 words | Technical references/assessment audit; Batch 07–08 pedagogical enhancements; Batch 20 ML technical sources; Batch 16 assessment reconciliation | Preserve core ML/DL teaching; clarify taxonomy, training/inference, backpropagation, generalization and leakage; reconcile legacy TXT assessments with in-chapter items | High |
| 04 | 5,002 words | Symbolic/data-driven audit; Batch 07–08 enhancements; Batch 21 symbolic/hybrid sources; Batch 16 assessment reconciliation | Preserve symbolic AI, expert systems and data-driven/hybrid distinctions; correct historical attribution and MYCIN certainty-factor explanation; reconcile assessment duplicates | High |
| 05 | 5,328 words | System architecture audit; Batch 22 architecture brief; Batch 07–08 enhancements; Batch 16 assessment reconciliation | Integrate application layers, request lifecycle, RAG, bounded agents/tool calling, security, monitoring and human oversight; reconcile assessments | High |
| 06 | 5,612 words | Data quality audit; Batch 09 refinement; Batch 23 generative AI/LLM brief | Preserve data-quality foundations; integrate leakage, missingness (MCAR/MAR/MNAR), synthetic-data evaluation and practical LLM concepts where appropriate to the established chapter boundary | High |
| 07 | 5,488 words | Capabilities/limitations audit; Batch 10 calibration refinement; Batch 24 applications brief; Batch 17 assessment inventory | Preserve capability/limitation and calibration learning; carefully restructure the historically defective XHTML list nesting; explicitly link questions to answer keys and rubric | Critical |
| 08 | 5,992 words | Real-world applications audit; Batch 11 impact evaluation; Batch 25 ethics/governance brief | Preserve sector applications; strengthen measurable impact evaluation, baseline/outcome/harm indicators and feasibility gates; ensure governance material is placed consistently with Chapter 9 | High |
| 09 | 7,545 words | Ethics/governance assessment audit; Batch 12 incident response; Batch 26 future-of-AI brief | Preserve ethics, governance, law and accountability; include incident response and clear jurisdiction/date qualifications; resolve overlap with future-facing material | High |
| 10 | 7,882 words | Intelligent-world/future audit; Batch 13 scenario planning; Batch 27 professional-practice capstone | Preserve intelligent-world and future scenarios; integrate professional AI workflow, prompt framework, privacy, least privilege, human approval, capstone rubric and 30-day action plan | High |

**Important boundary note:** Batch 24 is titled Chapter 7 applications, while the historical EPUB audit describes Chapter 7 as capabilities/limitations and Chapter 8 as real-world applications. Do not blindly paste the brief into a chapter. Resolve this title/scope mismatch against the original V2.9 contents or the detailed audit reports before integration.

## 3. Cross-course issues already evidenced

1. Chapter 7's XHTML structure was historically defective: most body content was nested in long ordered lists and semantic heading count was unusually low. Rebuild its structure deliberately while preserving reading order and text.
2. Chapters 1–2 need semantic heading normalization; numbered examples and list items must not be converted into headings.
3. Legacy TXT assessments in Chapters 3–5 were separate from the EPUB's in-chapter assessments. Classify each as exact duplicate, near duplicate, unique/complementary, conflicting or unverified before deciding what to retain.
4. Verify every answer against its actual question; mere presence of an answer key is insufficient.
5. Standardize Arabic terminology, English technical equivalents, glossary policy, learning outcomes, exercise labels and rubric totals.
6. Preserve useful existing Arabic figures and restore only visuals that materially teach.
7. Regenerate PDF and EPUB from one approved Arabic source; do not patch formats independently.

## 4. Recovery workflow

### Phase A — Restore source bytes
1. Continue searching for the original V2.10 EPUB using the recorded filename and SHA-256.
2. If recovered, copy it unchanged to a preserved baseline and verify its hash before edits.
3. If it cannot be recovered, use the strongest surviving source materials and mark every passage as one of:
   - recovered verbatim from a source file;
   - reconstructed editorially from documented evidence;
   - newly authored to fill a documented gap.

### Phase B — Rebuild the canonical source
1. Create one complete Arabic Markdown source file per chapter under `source/chapters/`.
2. Save and commit each complete chapter immediately after drafting/recovery.
3. Include learning outcomes, teaching text, worked examples, activities, assessment, answer guide, glossary and concise references.
4. Maintain a source/provenance note at the end of each chapter file during recovery; remove internal notes only from the customer edition, not from the audit trail.
5. Assemble the ten chapter files into one versioned canonical source only after chapter-level review.

### Phase C — Produce customer files
Generate synchronized PDF and EPUB from the same frozen source; run EPUBCheck, reader rendering checks, PDF visual checks, ZIP integrity tests and file-open verification. Record exact sizes and SHA-256 hashes. Do not publish or sell until every release gate passes.

## 5. First production sequence

1. Resolve the Chapter 7/8 scope mismatch.
2. Recover or reconstruct Chapters 1–2 using their reconciliation and historical audit records.
3. Reconcile assessment blocks in Chapters 3–5.
4. Integrate and review Chapters 5–10 briefs against the established chapter boundaries.
5. Run a complete consistency pass and create the canonical source.

## 6. Current status

- Historical source content: documented as previously inspected, but original bytes not recovered in this session.
- Chapter audit and development evidence: present in GitHub.
- Canonical editable source: not yet rebuilt.
- EPUB/PDF/customer ZIP: not recovered or regenerated.
- Commercial release: **NOT APPROVED FOR SALE**.

This map is a recovery control document, not a claim that the book has been reconstructed.
