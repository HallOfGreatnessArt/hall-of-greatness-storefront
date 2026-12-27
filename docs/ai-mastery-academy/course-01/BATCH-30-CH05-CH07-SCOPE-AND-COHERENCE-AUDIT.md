# Batch 30 — Chapter 5 / Chapter 7 Scope and Coherence Audit

Date: 2026-12-06
Branch: `ai-mastery-course01-v2-planning`
Status: Editorial boundary audit recorded; no release gate closed.

## Files inspected
- Chapter 5: `source/chapters/05-how-ai-systems-work-ar.md`
  - Git blob at inspection: `8cc8e5b2e81d4c3a3c7e22611783c0bdb6bc5e27`
  - 3,895 whitespace-delimited words (approximate).
  - 12 numbered instructional sections, plus learning map, outcomes, assessment, project, glossary and references.
- Chapter 7: `source/chapters/07-ai-capabilities-limitations-ar.md`
  - Git blob at inspection: `b3249ec49ee7922da2820ca9445beeb25663a5ff`
  - 3,699 whitespace-delimited words (approximate).
  - 14 numbered instructional sections, plus learning map, outcomes, assessment, project, glossary and references.

## Boundary decision
The chapters have related concepts, but their intended teaching jobs are distinct:

| Topic | Chapter 5 responsibility | Chapter 7 responsibility |
|---|---|---|
| Model and application | Explain components, orchestration and request flow | Explain capability claims and limits of the model/system |
| RAG and tools | Explain how retrieval and tool calls are wired and governed | Explain retrieval/tool failure modes and how to respond to them |
| Deployment and monitoring | Explain operational lifecycle, telemetry and controls | Explain robustness, calibration and evidence needed to judge reliability |
| Human oversight | Explain where approval and authorization gates belong in the architecture | Explain when to verify, abstain, escalate or stop based on uncertainty and impact |
| Security | Explain practical system controls and permissions | Explain adversarial inputs and limitations as risks to evaluate |

## Findings
1. Chapter 5 already explains the system architecture, request lifecycle, RAG, tool calling, deployment, monitoring, security and human approval.
2. Chapter 7 develops a different layer: capability scope, prediction versus recommendation versus decision, language/multimodal limitations, error taxonomy, uncertainty, calibration, robustness, adversarial risks, bias/fairness, oversight models and operational decision thresholds.
3. Some overlap is necessary for continuity. The current chapter outlines do not show a duplicated full section or a reason to delete either chapter.
4. Keep Chapter 5 focused on implementation and system operation. Keep Chapter 7 focused on evaluation, limitations, uncertainty and response decisions.
5. In final editorial pass, remove only repeated explanatory paragraphs if found in full-text comparison; preserve short cross-references and examples that serve different learning outcomes.
6. Chapter 7's Markdown source has 14 numbered sections. This is a source-level heading observation only; it does not establish XHTML/EPUB semantic heading correctness. The earlier EPUB audit finding of two semantic headings remains a separate unresolved package/content-conversion issue until the rebuilt EPUB is tested.

## Release and preservation status
- No chapter was deleted or renumbered in this batch.
- No EPUB/PDF/ZIP was generated or validated in this batch.
- This audit does not certify answer-key correctness, claim-level sourcing, accessibility or reader rendering.
- Commercial release remains NOT APPROVED until all recorded release gates are completed.

## Next action
Continue with Chapter 7 item-level assessment and answer-key verification, then proceed to Chapter 8 cross-chapter coherence. Re-test Chapter 7 semantic headings in the canonical rebuilt EPUB, not by inference from Markdown.
