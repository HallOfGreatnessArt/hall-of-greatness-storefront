# Batch 18 — Claim-to-Source Verification Register (All Ten Chapters)

**Date:** 2026-12-05  
**Basis:** Existing chapter audit records in this repository (Chapters 1–10) plus official/primary institutional source checks performed for this batch.  
**Important limitation:** The EPUB/TXT/PDF binaries were not available in the active working filesystem during this batch. This report therefore consolidates and strengthens the existing audit evidence; it does **not** claim a fresh line-by-line review of every sentence in the manuscript. Claim-level release approval remains open until the canonical source is available and each claim is mapped to an exact in-text citation/location.

## 1. Evidence-status definitions

- **VERIFIED — bibliographic identity/scope:** The official publisher/institutional record confirms that the source exists and what it covers. This does not automatically verify every manuscript claim.
- **PARTIAL SUPPORT:** The source is relevant, but the claim needs a more precise citation, page/section/table, qualification, or a second source.
- **INCOMPLETE METADATA:** Author, title, date, DOI/URL, edition, report number, or publication details are incomplete or need confirmation.
- **PRIMARY SOURCE REQUIRED:** The claim describes a specific historical event, technical contribution, product release, experiment, or benchmark and should cite the original paper, official announcement, or authoritative record.
- **CURRENCY / JURISDICTION REVIEW:** The claim may change over time or depends on jurisdiction, effective date, role, or legal status.
- **NOT YET MAPPED:** A source appears in the bibliography or prior audit, but no claim-by-claim in-text mapping is evidenced.

## 2. Cross-course source register

| Source / record | Official identity check | Proper use in course | Status / caution |
|---|---|---|---|
| OECD Recommendation on AI, OECD/LEGAL/0449 | Official OECD legal-instrument record confirms adoption 22 May 2019; definition update 8 Nov 2023; further revision 3 May 2024. https://legalinstruments.oecd.org/en/instruments/oecd-legal-0449 | OECD principles, recommendation status, and the updated AI-system definition | **VERIFIED** for identity and revision chronology. Do not conflate the 2023 definition revision with the 2024 broader amendment. It is a recommendation, not itself a universally binding statute. |
| OECD (2024), Explanatory Memorandum, OECD AI Papers No. 8, DOI 10.1787/623da898-en | Prior Chapter 1 audit records official OECD bibliographic verification. | Explain the updated definition and interpretive clarifications | **VERIFIED** for identity; exact in-text claim mapping still **NOT YET MAPPED**. |
| NIST AI RMF 1.0, NIST AI 100-1, DOI 10.6028/NIST.AI.100-1 | Prior Chapter 1 audit records official NIST bibliographic verification and voluntary, use-case-agnostic status. | Risk-management concepts and lifecycle framing | **VERIFIED** for identity/scope. Do not describe this voluntary framework as a legal mandate. |
| NIST Generative AI Profile, NIST AI 600-1, DOI 10.6028/NIST.AI.600-1 | NIST record confirms publication 26 July 2024; updated 8 April 2026; companion profile to AI RMF 1.0 for generative AI. https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence | Generative-AI risk examples and risk-management practices | **VERIFIED** for identity and purpose. Map each specific risk claim to the relevant section; do not treat it as exhaustive regulation. |
| Stanford HAI, 2026 AI Index Report | Official Stanford HAI report and chapter pages are available. https://hai.stanford.edu/ai-index/2026-ai-index-report | Dated claims on technical performance, economy, medicine, education, policy, governance and public opinion | **VERIFIED** as a 2026 report. Every numerical or comparative claim must cite the exact chapter, figure/table, population, period and metric. Avoid using the report as blanket support for general claims. |
| European Commission AI Act implementation timeline | Official AI Act Service Desk timeline includes staged application milestones and subsequent amendments. https://ai-act-service-desk.ec.europa.eu/en/ai-act/timeline/timeline-implementation-eu-ai-act | EU AI Act application dates and staged obligations | **CURRENCY / JURISDICTION REVIEW REQUIRED.** State EU territorial scope, affected actor, provision, effective date and any amendment. Do not present EU law as globally applicable. Recheck at release. |
| Congressional Research Service, Artificial Intelligence: Background, Selected Issues | CRS historical overview describes roots in the 1940s, Dartmouth proposal in 1955 and workshop in 1956, and broad AI winter context. https://www.congress.gov/crs_external_products/R/PDF/R46795/R46795.3.pdf | High-level historical context only | **PARTIAL SUPPORT.** For a specific invention, paper, experiment or benchmark, cite the primary work rather than relying solely on a survey. |
| Turing (1950), “Computing Machinery and Intelligence” | Chapter 2 audit reports the original paper and DOI are listed. | Turing's question and imitation-game framing | **PRIMARY SOURCE REQUIRED at claim location.** Verify full bibliographic metadata and exact statement in the canonical manuscript. |
| Dartmouth proposal (1955) and workshop (1956) | Chapter 2 audit reports the proposal's 1955 date and 2006 republication in AI Magazine. | Distinguish proposal date from workshop date | **PRIMARY SOURCE REQUIRED.** Do not imply that all AI research or ideas originated at the workshop. |
| Silver et al. (2016), AlphaGo; Vaswani et al. (2017), Transformer; Brown et al. (2020), GPT-3 | Prior chapter audit identifies these as required direct technical references; current manuscript mapping not established in this batch. | Specific research milestones and model/architecture contributions | **PRIMARY SOURCE REQUIRED / NOT YET MAPPED.** Cite original paper and distinguish research publication from product release. |
| OpenAI ChatGPT launch announcement (30 Nov 2022) | Prior Chapter 2 audit identifies the official dated release announcement as a needed source. | Public release date and product description at launch | **PRIMARY/official source required.** Do not use launch date as the beginning of AI or of generative-AI research. |

## 3. Ten-chapter claim-to-source risk matrix

| Chapter | Main claim families requiring mapping | Existing audit evidence | Batch 18 disposition |
|---|---|---|---|
| 1 — AI foundations | Definition of AI; OECD definition and adaptiveness; system inputs/outputs; AI RMF status | Four bibliography entries had identity checks; selected MCQ/T-F keys and rubrics checked in Chapter 1 audit | **PARTIAL PASS.** Decide exact use of “Adaptiveness” vs “Adaptability”; map each definition and risk claim to exact source passages. |
| 2 — History | Turing, Dartmouth, Logic Theorist, Perceptron, Lisp, AI winters, Deep Blue, AlexNet, AlphaGo, Transformer, GPT-3, ChatGPT, current agents | Prior audit checked selected chronology and assessment; identified missing direct sources for Logic Theorist, Rosenblatt, McCarthy, AlphaGo, GPT-3, ChatGPT and AI-winter context | **PRIMARY SOURCE GAPS.** Highest priority for historical chronology and modern milestones. |
| 3 — AI/ML/DL | AI⊃ML⊃DL; learning types; training/inference; backpropagation; generalization; leakage; LLMs | Prior audit found core distinctions broadly sound; identified technical qualifications and incomplete reference mapping | **PARTIAL SUPPORT.** Add exact primary/authoritative citations for technical definitions and data leakage; map statements about model updating and LLMs. |
| 4 — Symbolic/data-driven AI | Knowledge representation, inference, expert systems, DENDRAL/MYCIN/XCON, hybrid systems | Prior audit found relevant bibliography and aligned assessment; DENDRAL direct source and several metadata checks remain open | **PARTIAL SUPPORT.** Add direct DENDRAL evidence; verify Feigenbaum, Kautz and Garcez metadata; cite each historical system at point of use. |
| 5 — System architecture | Model vs system, training/inference, agents/tools, monitoring, security, prompt injection | Prior audit found core explanations sound; agent/tool security and prompt-injection coverage needs stronger sources | **PARTIAL SUPPORT.** Add authoritative agent-security and prompt-injection sources; map lifecycle, monitoring and security controls to specific sources. |
| 6 — Data quality | Missingness, leakage, representativeness, synthetic data, provenance, metrics, drift | Prior audit identified incomplete bibliographic details and missing direct sources for leakage, datasheets, provenance and synthetic-data privacy | **INCOMPLETE METADATA / PRIMARY SOURCES REQUIRED.** Complete exact references and map each data-governance and evaluation claim. |
| 7 — Capabilities/limitations | Calibration, hallucination, uncertainty, robustness, fairness, benchmark claims, Stanford AI Index 2026 | Prior audit found relevant sources but abbreviated metadata and no exact section mapping for current claims | **CURRENCY / CLAIM MAPPING REQUIRED.** Every “current AI can…” claim needs date, system/version, task, benchmark, metric and source section. |
| 8 — Applications | Health, education, agriculture, transport, finance, energy, cybersecurity, Egypt/Arab examples | Prior audit identified a sound institutional base but requires sector-specific deployment evidence and local dated statistics | **PARTIAL SUPPORT.** Distinguish research, pilot, deployment and regulated product; source local statistics and impact claims individually. |
| 9 — Ethics/governance | Legal obligations, privacy, fairness, transparency, safety, cyber, deepfakes, employment, agents | Prior audit found relevant OECD, UNESCO, NIST, WHO and EU sources; jurisdictional precision and Egypt-specific law remain open | **CURRENCY / JURISDICTION REVIEW REQUIRED.** Label law vs recommendation vs standard vs voluntary framework; identify jurisdiction and effective date. |
| 10 — Intelligent world/future | AI Index 2026, smart cities, cloud/edge, digital twins, sustainability, work, scenarios | Prior audit identified current institutional sources; exact 2026 report sections/tables and future-claim evidence remain open | **CURRENCY / SCENARIO QUALIFICATION REQUIRED.** Separate measured current state, trend, forecast and hypothetical scenario. |

## 4. Priority correction queue

### P0 — Must resolve before release
1. Add direct primary references for the Chapter 2 chronology: Logic Theorist; Rosenblatt's perceptron paper; McCarthy/Lisp; AlphaGo; GPT-3; ChatGPT official release; and clearly qualified AI-winter history.
2. Verify all references cited for 2026 claims in Chapters 7 and 10 against the exact report edition, chapter, figure/table and publication date.
3. Audit every legal statement in Chapter 9 and any legal claims elsewhere for jurisdiction, scope, effective date and normative status.
4. Add claim-level in-text citation mapping for all ten chapters; bibliography presence alone is insufficient.
5. Complete full metadata for abbreviated references: authors, exact title, year, venue/publisher, volume/issue/pages where relevant, DOI or stable official URL, and access date for live sources.

### P1 — Technical evidence strengthening
6. Chapter 3: primary/authoritative support for leakage, split strategy, calibration and model-update claims.
7. Chapter 4: direct DENDRAL source and authoritative records for MYCIN/XCON where historical details are stated.
8. Chapter 5: authoritative agent/tool-use security, prompt-injection, least-privilege and incident-control references.
9. Chapter 6: data documentation/datasheets, provenance, synthetic-data privacy and time-series leakage sources.
10. Chapter 8: clinical/sector deployment evidence, official local statistics, and case-specific evidence of measured outcomes.

### P2 — Editorial and source hygiene
11. Standardize Arabic/English terminology and ensure the glossary does not silently replace terms from cited standards.
12. Put citations beside the specific claim they support; avoid end-of-paragraph citation clusters where support is ambiguous.
13. Distinguish primary evidence, institutional guidance, standards, legislation, textbooks and illustrative examples in the reference notes.
14. Label hypothetical cases and illustrative data explicitly; never imply that a simulated example is a real deployment or measured result.

## 5. Required claim-level register format

The next source-mapping pass must create one row per material factual/technical/legal claim, using:

| Field | Required content |
|---|---|
| Claim ID | CHxx-CLxxx |
| Chapter/section | Exact chapter, heading and paragraph/page/EPUB location |
| Claim text | Short faithful extract or concise normalized statement |
| Claim type | Historical / technical / empirical / legal / forecast / illustrative |
| Source | Full bibliographic record and stable URL/DOI |
| Source location | Page, section, table, figure or paragraph |
| Support rating | Full / partial / none / conflicting |
| Currency | Current / dated / needs recheck |
| Required action | Keep / qualify / correct / replace / add source |
| Status | Open / verified / corrected / author decision |

## 6. Batch 18 result and limits

- Consolidated the ten existing chapter audit records into a single course-wide source-risk matrix.
- Verified official identity/scope for the OECD AI Recommendation and revisions, NIST Generative AI Profile, Stanford HAI 2026 AI Index, and the European Commission AI Act implementation timeline.
- Confirmed that 2026 AI Index material is available as a dated report; specific claims still require chapter/figure/table mapping.
- Identified legal currency and jurisdiction as a release-critical risk, particularly for EU AI Act statements.
- Identified primary-source gaps in the Chapter 2 history and technical/sector source gaps across Chapters 3–8.
- **No claim-level source gate is closed by this batch.** The current report is an evidence register and prioritized verification plan, not a certification of every manuscript claim.

**Release status: INTERNAL QA ONLY — NOT APPROVED FOR SALE.**
