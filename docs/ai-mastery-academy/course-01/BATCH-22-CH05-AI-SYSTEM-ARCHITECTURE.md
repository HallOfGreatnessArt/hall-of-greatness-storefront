# Batch 22 — Chapter 5: AI System Architecture (Practical Course Pass)

**Date:** 2026-12-05  
**Working principle:** Practical educational quality over exhaustive academic review.  
**Status:** Chapter 5 improvement plan and concise source notes recorded; manuscript integration awaits canonical editable source.

## 1. Recommended chapter structure

1. From model to working AI application
2. Core architecture: user/interface, application logic, model, data/knowledge, tools/APIs, guardrails and monitoring
3. Request lifecycle: input → validation → context/retrieval → model → optional tool call → output validation → response/action → logging
4. RAG: ingestion, chunking, indexing, retrieval, context assembly, answer generation and source display
5. Agents and tool use: bounded goals, tool selection, execution, result checking and handoff
6. Deployment and operations: versioning, latency, cost, quality, availability, feedback and rollback
7. Security and human oversight
8. Practical architecture exercise and chapter assessment

## 2. Core teaching model

Explain these as distinct layers:
- **Model:** the component that generates predictions, classifications, embeddings or other outputs.
- **Application/orchestrator:** controls workflow, prompts, state, validation and routing.
- **Knowledge/data layer:** databases, documents, vector indexes and other authorized sources.
- **Tools/integrations:** explicitly defined functions, APIs and external services.
- **Safety and governance:** permissions, privacy, policy checks, human approval and audit records.
- **Operations:** monitoring, evaluation, version control, incident response and rollback.

A model alone is not a complete production AI system. The application around it determines what information it receives, which actions it can request, what gets validated and what is recorded.

## 3. Practical RAG explanation

Teach the pipeline in six plain-language steps:
1. Collect authorized, relevant source documents.
2. Clean and split content into meaningful chunks; preserve document identity and metadata.
3. Create searchable representations and store them in an index.
4. Retrieve the most relevant passages for a user's question.
5. Give the retrieved passages to the model as context, with clear instructions to distinguish evidence from missing information.
6. Present an answer with source references where available; abstain or ask for clarification when evidence is insufficient.

Important caveat: RAG can improve access to relevant information, but does not guarantee truth, completeness, freshness or correct citations. Retrieval quality, source quality, permissions and evaluation still matter.

## 4. Agents and tool calling

Use a simple example: a travel-planning assistant may search approved sources, call a weather service, compare options and draft an itinerary. It should not purchase tickets or change a booking without the required authorization and confirmation.

Explain the action cycle:
- receive a bounded task;
- choose from a limited set of permitted tools;
- request a structured tool call;
- validate arguments and permissions in application code;
- execute the tool outside the model;
- return the result to the model;
- verify the final answer/action;
- require human approval for consequential operations.

Do not describe a tool call as the model directly executing arbitrary code or having unrestricted access. Function/tool calling is an application-mediated interface.

## 5. Security and reliability essentials

Include a concise checklist:
- Treat user input and retrieved documents as untrusted data.
- Defend against direct and indirect prompt injection; retrieved text must not become higher-priority instructions.
- Apply least privilege: tools receive only the access and actions they need.
- Validate tool arguments and model outputs before downstream use.
- Require human approval for financial, legal, medical, account-changing or otherwise high-impact actions.
- Protect secrets and personal data; minimize retention and access.
- Log important events without unnecessarily recording sensitive content.
- Test failure cases, abuse cases, data leakage and permission boundaries.
- Set limits for cost, rate, execution time and retries.
- Provide safe fallback, escalation and rollback.

Use OWASP's current LLM/agentic security materials for examples, but avoid presenting a changing “Top 10” list as permanent. NIST AI 600-1 is a risk-management profile, not a software architecture specification.

## 6. Suggested classroom exercise

**Scenario:** A customer-support assistant answers questions from a company's approved help documents and can check an order status.

Learners draw the architecture and label:
- chat interface;
- application/orchestrator;
- approved document store and retrieval;
- language model;
- order-status API;
- identity and permission checks;
- output validation;
- human escalation;
- monitoring and audit log.

Then discuss three failures:
1. A retrieved document contains malicious instructions.
2. The user asks for another customer's order.
3. The model invents a refund confirmation although the refund API returned an error.

Expected lessons: retrieval is not authorization; tools must enforce access control; model text is not proof that an external action succeeded.

## 7. Concise source notes

- NIST, *Artificial Intelligence Risk Management Framework: Generative Artificial Intelligence Profile*, NIST AI 600-1 (2024; NIST page updated 2026): https://doi.org/10.6028/NIST.AI.600-1 — useful for lifecycle risk management and governance, not a prescriptive architecture.
- OWASP GenAI Security Project, Top 10 for LLM Applications: https://owasp.org/www-project-top-10-for-large-language-model-applications/ — practical security risk categories including prompt injection, insecure output handling, sensitive information disclosure and excessive agency. Security lists evolve; check the current version when publishing.
- OpenAI developer documentation, “Using tools”: https://developers.openai.com/api/docs/guides/tools — current example of built-in tools, function calling and remote MCP integration.
- OpenAI developer documentation, “Function calling”: https://developers.openai.com/api/docs/guides/function-calling — illustrates structured tool interfaces and application-mediated execution.
- OpenAI developer documentation, “Building agents”: https://developers.openai.com/tracks/building-agents — practical discussion of tools, orchestration and retrieval-augmented generation.

These sources support the chapter's general teaching points; product-specific API details should be labelled as examples and checked for currency before publication.

## 8. Editorial decision

Keep the chapter visual and practical. Add:
- one architecture diagram;
- one RAG pipeline diagram;
- one tool-call sequence diagram;
- the customer-support exercise above;
- a short glossary for model, orchestrator, API, RAG, agent, guardrail, observability and human-in-the-loop.

Avoid an extended catalogue of frameworks or vendor-specific implementation steps. The aim is that a learner can explain and sketch a safe, basic AI application architecture.

## 9. Scope

This is a practical chapter development brief, not a claim that the manuscript has already been edited. The canonical manuscript file was not available in the active workspace in this batch. Integrate the additions into the editable master when available, then perform one chapter-level clarity and consistency pass.

**Status: BATCH 22 PLAN RECORDED — MANUSCRIPT INTEGRATION PENDING — NOT A RELEASE APPROVAL.**
