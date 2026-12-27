# Batch 23 — Chapter 6: Generative AI and Large Language Models

**Date:** 2026-12-06  
**Approach:** Streamlined educational-course development; practical clarity and learner value first.  
**Status:** Chapter improvement brief saved; integration into canonical manuscript pending.

## 1. Recommended learning outcomes

By the end of this chapter, learners should be able to:
- Explain in simple terms what generative AI and a large language model (LLM) do.
- Describe tokens and context windows without confusing them with words or permanent memory.
- Write and improve a structured prompt for a real task.
- Recognize common hallucinations and verify important outputs.
- Identify common text, image, audio and multimodal workflows.
- Choose an appropriate human-review step for consequential use.

## 2. Suggested chapter flow

1. What generative AI creates — and what it does not guarantee.
2. How an LLM generates text: learned statistical patterns and next-token generation, explained conceptually without claiming human-like understanding.
3. Tokens, context windows and conversation context.
4. Prompt engineering: goal, context, instructions, constraints, examples and output format.
5. Multimodal generation and perception: text, images, audio and combinations.
6. Hallucinations, uncertainty, bias, outdated information and verification.
7. Practical workflow: draft → inspect → verify → revise → approve.
8. Hands-on exercises, review questions and a mini-project.

## 3. Core explanations to include

### Generative AI and LLMs
Generative AI systems produce new content such as text, images, audio, video or code. An LLM is a model trained to process and generate language. It produces outputs based on learned patterns and the current input/context; fluent wording alone is not evidence that a statement is true.

Avoid describing an LLM as a database that simply retrieves memorized answers, or as a human mind. Explain that some applications connect models to external search, files, tools or databases, but those are additional system components.

### Tokens and context window
- A token is a unit used by a model to process input and output; it may be a whole word, part of a word, punctuation or other text unit.
- Token counts are not the same as word counts and vary with language and tokenizer.
- The context window is the amount of tokenized information a model can consider in a request, subject to the specific model's limits.
- Context is not the same as permanent memory. A conversation may be truncated, summarized or managed by the application.
- Do not publish a single fixed context-window size as universal; model limits change and differ by model.

### Prompt engineering
Teach a reusable six-part prompt structure:
1. **Goal:** What outcome is required?
2. **Context:** What background or source material matters?
3. **Task:** What should the model do?
4. **Constraints:** What must it include or avoid?
5. **Output format:** Table, checklist, outline, email, code, etc.
6. **Quality check:** Ask it to flag uncertainty, missing information and claims needing verification.

Include a weak-vs-improved prompt example and demonstrate iteration. Emphasize that prompts improve direction and consistency but do not guarantee factual accuracy.

### Hallucinations and verification
Explain that a hallucination is plausible-sounding content that is false, unsupported or fabricated. Practical warning signs:
- exact quotations, statistics, citations or legal/medical claims without traceable evidence;
- confident answers to ambiguous or underspecified questions;
- references that cannot be found or do not support the statement;
- outdated facts presented as current.

Teach a simple verification routine:
- identify high-impact claims;
- check them against reliable primary or official sources;
- open the cited source and confirm it supports the exact point;
- compare dates, units, names and context;
- say “not verified” or ask for clarification when evidence is missing.

### Multimodal AI
Explain the difference between generating content and interpreting input. A multimodal system may accept or produce different combinations of text, images and audio; capabilities vary by model and product. Avoid implying every model supports every modality, or that video/audio processing works identically across services.

## 4. Practical classroom exercises

### Exercise A — Improve a prompt
Weak prompt: “Write about AI.”

Learner task: transform it into a prompt for a 500-word beginner-friendly guide for small-business owners, with three practical examples, a short glossary, no unsupported statistics and a final checklist.

### Exercise B — Detect unsupported claims
Provide a short AI-generated answer containing:
- one plausible but unsupported statistic;
- one outdated claim;
- one invented reference.
Learners mark each claim, identify what evidence is needed and rewrite the answer responsibly. Label the exercise text as fictional.

### Exercise C — Multimodal workflow
Ask learners to plan a workflow in which a user supplies a product photo and requests an accessible product description. Identify what the model can infer, what it cannot safely assume, and which details require confirmation.

### Mini-project
Create a reusable prompt pack for one real task in education, customer support, research or small business. Include the prompt, two test inputs, a quality checklist and one example of a corrected output.

## 5. Suggested visuals and learning aids

- Simple LLM generation diagram: input/context → tokenization → model processing → generated tokens → output.
- Context-window illustration showing that the available context is limited and model-dependent.
- Prompt anatomy diagram with the six prompt components.
- Verification flow: claim → source → support check → date/context check → use or qualify.
- Multimodal grid showing text, image and audio input/output combinations, labelled “capabilities vary by model.”

## 6. Concise source notes

- OpenAI, “Understanding and counting tokens” (Help Center): https://help.openai.com/en/articles/4936856-understanding-and-counting-tokens — plain-language token explanation and cautions about word-count estimates.
- OpenAI API documentation, “Prompt engineering”: https://developers.openai.com/api/docs/guides/prompt-engineering — instructions, context, examples, model-specific prompting and evaluation guidance.
- OpenAI API documentation, “Conversation state”: https://developers.openai.com/api/docs/guides/conversation-state — context-window and conversation-state concepts.
- OpenAI API documentation, “Models”: https://developers.openai.com/api/docs/models — current model-specific capabilities and limits; consult at publication time rather than hardcoding values.
- NIST, *Artificial Intelligence Risk Management Framework: Generative Artificial Intelligence Profile*, NIST AI 600-1: https://doi.org/10.6028/NIST.AI.600-1 — broader risks and responsible-use context.

These sources are teaching references, not endorsements of one vendor. Product features and model limits change; keep examples dated or vendor-neutral where possible.

## 7. Editorial and assessment checklist

- Explain technical terms on first use.
- Use at least two familiar everyday examples and one workplace example.
- Distinguish generated content from verified facts.
- Avoid anthropomorphic claims such as “the model knows” unless clearly used as informal shorthand.
- Do not equate context window with long-term memory.
- Avoid fixed token/context limits unless tied to a named model and checked immediately before publication.
- Include answer guidance for exercises and an assessment covering understanding, application and critical evaluation.

## 8. Scope and next action

This batch records the chapter structure, teaching explanations, exercises, visuals and concise references. It does not claim that the source manuscript has been edited. Integrate the material into the canonical editable master, then perform one focused chapter review for clarity, repetition, examples and assessment alignment.

**Status: BATCH 23 RECORDED — MANUSCRIPT INTEGRATION PENDING — NOT A RELEASE APPROVAL.**
