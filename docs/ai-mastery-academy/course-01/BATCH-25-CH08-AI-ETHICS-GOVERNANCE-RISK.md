# Batch 25 — Chapter 8: AI Ethics, Governance and Risk

**Date:** 2026-12-06  
**Approach:** Practical educational course; concise source checks, clear examples and actionable safeguards.  
**Status:** Chapter development brief saved; canonical manuscript integration pending.

## 1. Learning outcomes

Learners should be able to:
- Identify common ethical and operational risks in AI systems.
- Explain privacy, fairness, transparency, accountability and safety in plain language.
- Recognize why bias can enter through data, design, deployment and feedback.
- Apply a simple risk review before using or deploying an AI system.
- Decide when human review, appeal, escalation or stopping a system is necessary.

## 2. Recommended chapter structure

1. Why AI ethics and governance matter.
2. Privacy, consent and responsible data handling.
3. Bias, fairness and unequal impact.
4. Transparency, explainability and user awareness.
5. Accountability and human oversight.
6. Safety, security and misuse.
7. Governance frameworks and regulatory awareness.
8. A practical AI risk checklist and scenario exercise.

## 3. Core topics in learner-friendly language

### Privacy and data protection
Explain data minimization, purpose limitation, consent/legal basis where applicable, access controls, retention limits and secure handling. Learners should not paste confidential, personal, health, financial or customer information into an AI service unless the organization has approved that service and the use is authorized.

Practical example: before asking an AI assistant to summarize customer complaints, remove unnecessary identifiers and use only an approved environment with appropriate access controls.

### Bias and fairness
Bias can arise from unrepresentative data, historical inequities, labeling choices, proxy variables, design assumptions and unequal deployment conditions. A model can perform differently across groups even when an overall accuracy score appears strong.

Teach a basic fairness review:
- identify who may be affected;
- check whether the evaluation data represents those groups and contexts;
- compare relevant error types and outcomes;
- investigate disparities rather than assuming one metric tells the whole story;
- document limitations and provide human review and appeal.

Do not promise that a single fairness metric or dataset can eliminate bias.

### Transparency and explainability
Tell users when AI is materially involved where appropriate. Explain what the system is intended to do, its limits, what data it uses at a high level, and how a person can challenge or correct an outcome.

Distinguish:
- **Transparency:** information about the system and its use.
- **Explainability:** an account of factors or process behind a particular output.
- **Interpretability:** how readily a person can understand the model's internal behavior.
A generated explanation is not automatically a faithful explanation of a model's internal process.

### Accountability and human oversight
An organization cannot transfer responsibility to a model or vendor. Identify an accountable owner, approval roles, escalation route, incident reporting process and review schedule.

Human oversight must be meaningful: reviewers need competence, time, authority, access to relevant evidence and the ability to override or stop the system. A nominal approval click is not effective oversight.

### Safety and security
Cover prompt injection, unsafe tool use, data leakage, malicious inputs, insecure outputs, model misuse, excessive permissions, and failures under unusual conditions. Apply least privilege, input/output validation, monitoring, rate/cost limits, testing and incident response.

Explain that safety is lifecycle work: design, procurement, testing, deployment, monitoring, updates and retirement.

## 4. Practical AI governance framework

Use a simple seven-step checklist for any proposed AI use:
1. **Purpose:** What problem is being solved, for whom, and why is AI appropriate?
2. **Impact:** Who could benefit or be harmed if the system is wrong?
3. **Data:** Is the data authorized, necessary, secure and representative?
4. **Performance:** What does good performance mean, and how will it be tested?
5. **Human control:** Who reviews, overrides, appeals and handles incidents?
6. **Transparency:** What should users know about AI involvement and limitations?
7. **Monitoring:** Who watches outcomes, records changes and decides when to pause or retire the system?

High-impact use, sensitive data, weak evidence or lack of meaningful human oversight should trigger stronger review or a decision not to deploy.

## 5. Governance frameworks and legal awareness

Introduce these as helpful frameworks, not interchangeable laws:
- **NIST AI Risk Management Framework (AI RMF 1.0):** voluntary risk-management framework organized around Govern, Map, Measure and Manage. The Generative AI Profile (NIST AI 600-1) adds GenAI-specific risk guidance.
- **OECD AI Principles:** international policy principles including inclusive growth, human-centred values, transparency, robustness/safety and accountability.
- **UNESCO Recommendation on the Ethics of AI:** human-rights-oriented ethical guidance adopted by UNESCO member states.
- **EU AI Act:** a binding EU regulation with a risk-based approach and phased application dates. Its obligations depend on role, system type, risk category and applicable dates; do not imply every AI use is prohibited or that every obligation applies immediately.
- **Local privacy and consumer laws:** requirements vary by jurisdiction and sector. Learners should consult current official guidance and qualified legal/compliance staff for real deployments.

Avoid giving legal advice or presenting a static list of dates as permanently current. Add a publication-date note and direct learners to official regulatory sources for updates.

## 6. Case exercise: AI recruitment screening

**Fictional scenario:** An organization proposes an AI tool to rank job applications.

Ask learners to identify:
- purpose and necessity of automated ranking;
- data provenance and whether historic hiring data contains past bias;
- whether the tool disadvantages groups or proxies for protected characteristics;
- accessibility and accommodation requirements;
- what candidates are told;
- who can review, correct or appeal results;
- how the organization tests outcomes and monitors changes;
- whether a less intrusive or lower-risk process would meet the need.

Expected lesson: a high overall score or vendor assurance is not enough. The organization needs evidence, governance, meaningful human review and a clear route for challenge.

## 7. Additional exercises

- **Privacy check:** rewrite an unsafe prompt so it uses only necessary, non-identifying information.
- **Bias investigation:** compare two hypothetical group error rates and propose further investigation without jumping to unsupported conclusions.
- **Oversight design:** specify who can pause a system, who handles appeals and what evidence is retained.
- **Go/no-go decision:** apply the seven-step checklist to a classroom, customer-support or healthcare scenario.

## 8. Concise source notes

- NIST, *AI Risk Management Framework (AI RMF 1.0)*: https://doi.org/10.6028/NIST.AI.100-1 — practical voluntary risk-management structure.
- NIST, *Artificial Intelligence Risk Management Framework: Generative Artificial Intelligence Profile* (NIST AI 600-1): https://doi.org/10.6028/NIST.AI.600-1 — generative AI risk considerations.
- OECD, *AI Principles*: https://oecd.ai/en/ai-principles — international policy principles for trustworthy AI.
- UNESCO, *Recommendation on the Ethics of Artificial Intelligence*: https://www.unesco.org/en/artificial-intelligence/recommendation-ethics — human-rights and ethics-oriented guidance.
- European Commission, *AI Act* official policy page: https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai — official overview and implementation information; check current updates and dates at publication.

## 9. Editorial checklist

- Keep the chapter practical, not a legal textbook.
- Use plain-language definitions and one concrete example per major principle.
- Distinguish ethical principles, voluntary frameworks and binding law.
- Do not claim that “human in the loop” alone guarantees safety.
- Avoid implying AI is inherently neutral or inherently unfair.
- Include a one-page governance checklist and clear end-of-chapter learning recap.
- Mark the recruitment example as fictional.

## 10. Scope and next action

This batch records the practical chapter brief, risk checklist, fictional case and concise framework references. It does not claim the source manuscript has been edited. Integrate into the canonical editable master, then perform one focused chapter-level clarity and consistency review.

**Status: BATCH 25 RECORDED — MANUSCRIPT INTEGRATION PENDING — NOT A RELEASE APPROVAL.**
