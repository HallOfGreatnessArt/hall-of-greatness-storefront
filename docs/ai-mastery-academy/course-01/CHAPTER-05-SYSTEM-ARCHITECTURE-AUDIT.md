# Chapter 5 — System Architecture, References and Assessment Audit

**Date:** 2026-12-05  
**Artifact:** `AI_MASTERY_ACADEMY_COURSE01_AR_v2.2_WORKING_ARABIC_FIGURES.epub`  
**Status:** PARTIAL PASS — chapter not approved for release.

## 1. Scope confirmed
Chapter 5 covers AI-system definitions and components, model vs system, data flow, model development/training, loss/backpropagation/optimization, inference, generative AI, agents, deployment, monitoring, security, reliability, a fictional customer-support system, an architecture lab, test, answer key, integrated-system project, summary, glossary and references.

## 2. Technical strengths to preserve
1. The chapter clearly distinguishes a model from the complete system around it.
2. It explains the flow from input and data preparation through model inference, application logic and output.
3. It correctly distinguishes training from inference.
4. It explains the division of roles: backpropagation calculates gradients; the optimizer uses them to update model parameters.
5. It warns that a high model-accuracy score alone does not establish business/system success.
6. It explicitly says that data drift is a signal for investigation, not proof by itself that model performance has deteriorated.
7. It correctly cautions against automatic retraining solely because drift was detected; validation, approval and rollback planning are needed.
8. The fictional customer-support architecture includes model output validation and human review, and does not claim that verification can eliminate every hallucination.
9. The integrated-system project asks for data, architecture, model choice, application logic, evaluation, monitoring, security and oversight.

## 3. Technical refinements required
1. **Training / validation / test:** The short-answer key refers to training and test data but the chapter should consistently explain the role of validation data in model selection and hyperparameter tuning. Test data should remain a final independent estimate and should not be repeatedly used to choose the model.
2. **Data flow vs model lifecycle:** Distinguish the operational inference path from the development lifecycle. Training is usually a separate controlled workflow, not a mandatory step every time a user submits a request.
3. **Agents:** Clarify that an agent loop may involve planning, tool selection, execution, observation and iteration, but actual behavior depends on system design, tool permissions, state handling and approval gates. Avoid implying that all agents have the same architecture.
4. **Tool security:** Add prompt-injection and untrusted-content risks when systems retrieve emails, documents or web content. Retrieved content must not be treated as trusted instructions.
5. **Least privilege and action control:** Add permission boundaries, allow-listed tools/actions, confirmation for consequential actions, audit logs, rate limits and emergency stop/rollback controls.
6. **Customer-support case:** Include privacy/data minimization, retention, access control, source provenance, unsupported promises, sensitive-case escalation, and tests for prompt injection or malicious customer content. Current indicators focus on service performance; add safety, privacy, fairness and harmful-response indicators.
7. **Evaluation of generated replies:** Separate classification quality from answer quality. Measure factual grounding, policy compliance, unsupported claims, correct escalation, privacy leakage and human correction rate; do not rely only on customer satisfaction.
8. **Backpropagation explanation:** Ensure it is not described as the optimizer itself. The existing short-answer key correctly distinguishes gradient calculation from parameter updates; make the main chapter wording equally precise.
9. **Model monitoring:** Distinguish data drift, concept drift, service degradation and outcome/impact changes. A change in input distribution does not automatically imply a change in the relationship between inputs and target.
10. **Diagram:** The restored Arabic lifecycle figure is an instructional overview. The chapter's actual system architecture code/flow diagram should be checked against the image and surrounding text so that training lifecycle and live inference are not conflated.

## 4. References
The bibliography includes:
- Russell & Norvig (2021);
- Goodfellow et al. (2016);
- Bishop (2006);
- Mitchell (1997);
- Vaswani et al. (2017);
- Sutton & Barto (2018);
- NIST AI RMF 1.0 (2023);
- NIST Generative AI Profile (2024);
- OECD AI Recommendation;
- ISO/IEC 22989:2022;
- Sculley et al. (2015), technical debt in ML systems.

The source set is relevant to the chapter's core technical material. The NIST 2024 profile is the relevant support for generative-AI risk claims, but the text should place the citation next to the relevant statement. Add a dedicated authoritative source for agent/tool-use security and prompt injection if those concepts are expanded. Map claims to sources rather than treating a bibliography entry as blanket support.

## 5. Assessment audit

### Multiple choice
The ten supplied answer-key entries were checked:
1. B — an AI system is a broader arrangement of components processing inputs and producing outputs for a goal.
2. B — the model may be one component of the full system.
3. B — training learns model parameters from training data.
4. A — inference uses the model to produce an output for a new input.
5. A — a loss function measures error according to a defined criterion.
6. B — backpropagation computes derivatives/gradients that show how parameters affect loss.
7. B — test data estimates performance on independent examples.
8. A — data drift is a change in the input-data distribution over time.
9. A — an agent may execute a sequence of steps and use tools within defined permissions.
10. C — high-impact use requires testing, monitoring and appropriate human oversight.

**Result:** Key matches the questions.

### True/false
1. Every AI system contains only one model — False.
2. A system may include software rules alongside a model — True.
3. Training and inference are identical — False.
4. Model quality may decline after deployment — True.
5. An agent may require human approval before a consequential action — True.

**Result:** Key matches all five statements.

### Short-answer and project rubric
- Five short-answer prompts have corresponding guidance.
- The project rubric totals 100 points (10 + 15 + 20 + 15 + 10 + 15 + 10 + 5).
- The project is comprehensive and appropriately requires architecture, data flow, monitoring and risk controls.
- Add explicit scoring for security testing and incident/rollback planning if they are required deliverables.

## 6. Pedagogical improvements
1. Add a clear diagram comparing the model development pipeline with the live inference path.
2. Add a worked example tracing one request through validation, retrieval, inference, policy rules, human review and final response.
3. Add a compact data split table: training, validation, test, and production monitoring data.
4. Add a small agent-permissions exercise: read-only tool vs write/action tool, with approval gates.
5. Add a monitoring dashboard example separating model metrics, service metrics, business outcomes, and safety/privacy metrics.
6. Add a failure/incident exercise requiring learners to decide when to disable automation, route to a human, or roll back.

## 7. Release decision
- Core architecture and training/inference explanations: broadly sound.
- Case study and project: useful but require stronger privacy/security/agent safeguards.
- MCQ/true-false keys and rubric arithmetic: PASS.
- References: relevant; claim-level mapping and agent-security source coverage remain open.
- Chapter 5: NOT APPROVED until refinements, citation mapping, figure/layout review and synchronized PDF export are complete.
