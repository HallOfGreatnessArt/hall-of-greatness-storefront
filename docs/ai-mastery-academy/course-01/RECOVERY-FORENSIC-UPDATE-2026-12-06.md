# Course 01 — Recovery Forensic Update
**Date:** 2026-12-06  
**Branch:** `ai-mastery-course01-v2-planning`  
**Status:** Evidence expanded; original binaries still not recovered.

## What was newly verified

1. Read the complete PR #84 commit list (85 commits) and inspected recursive Git trees at the key V2.1, V2.10 repair, and canonical-integration checkpoints.
2. The Git trees contain the chapter audit records, batch briefs, development log, and artifact registry. They do **not** contain the EPUB, PDF, or complete TXT manuscript binaries.
3. The PR #84 commit history records V2.10 package-repair work and later QA documentation, but the PR commits themselves do not preserve the EPUB binary.
4. Queried GitHub Actions runs for the initial PR commit, the V2.10 audit commit, and the canonical-integration checkpoint. No pull-request workflow runs were returned for those commits. The current Actions run list is dominated by storefront/Gumroad workflows; no Course 01 production workflow run was identified.
5. Repeated Library/conversation file search for the named V2.10 EPUB and complete Arabic TXT returned no results.

## Important inconsistency preserved, not silently resolved

The checked-in `WORKING-ARTIFACT-REGISTRY.md` lists historical local paths under `/mnt/data/` for V2.2–V2.10, and records the V2.10 SHA-256 as:

`5b98d085953feb5333454e43090d469dc28fce06409d7cb3ffaacaa510bc9eca`

However, the same registry labels V2.8 as the current working derivative, while its prose separately says V2.10 existed in the active working environment and was not committed to GitHub. The recorded paths and hash are evidence that these artifacts were reported at that time; they are **not** proof that the bytes remain retrievable now. No binary was downloaded or hash-reverified in this recovery session.

## Recovery decision

- Do not manufacture an EPUB from audit notes or claim that the historical V2.10 file has been recovered.
- Keep PR #84 open and in Draft; do not merge it into the storefront deployment branch.
- Treat the audit records and chapter briefs as salvageable editorial work, not as a substitute for the complete book.
- If the original V2.10 EPUB can be recovered from the machine/session where it was created, preserve it unchanged first and verify its SHA-256 before editing.
- If it cannot be recovered, rebuild from the strongest surviving source material with explicit labels for recovered text, editorial reconstruction, and newly authored passages. Save every complete chapter source file to this branch immediately after creation, then produce a versioned combined source.

## Current factual status

**Recovered:** GitHub audit/change-control history, chapter audits, development briefs, hashes and QA findings.  
**Not recovered:** EPUB bytes, full TXT manuscript bytes, PDF bytes, customer ZIP.  
**Commercial status:** NOT APPROVED FOR SALE.
