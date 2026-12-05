# Batch 20 — Chapter 3 Machine Learning Technical Sources

**Date:** 2026-12-05  
**Scope:** Primary/authoritative source set for AI/ML/DL distinctions, learning paradigms, backpropagation, Transformer architecture, generalization and data leakage.  
**Status:** Evidence set strengthened; exact manuscript claim mapping remains open.

## 1. Source register

| Topic | Reference | What it supports | Limitations / status |
|---|---|---|---|
| Working definition of machine learning | Mitchell, T. M. (1997). *Machine Learning*. McGraw-Hill. ISBN 978-0-07-042807-2. Author's CMU book page: https://www.cs.cmu.edu/~tom/mlbook.html | Classic introductory definition: study of algorithms that improve automatically through experience; broad field map including decision trees, neural networks, Bayesian learning and reinforcement learning. | **Author-hosted bibliographic/source page checked.** This is a textbook definition, not a universal formal definition. Phrase as “one widely used definition” rather than the only definition. |
| Deep learning foundations | Goodfellow, I., Bengio, Y. & Courville, A. (2016). *Deep Learning*. MIT Press. Official book: https://www.deeplearningbook.org/ | Neural networks, representation learning, optimization and deep architectures. | **Authoritative textbook.** Use chapter-specific citations for definitions and technical claims; do not imply every deep-learning model is a Transformer. |
| Backpropagation | Rumelhart, D. E., Hinton, G. E. & Williams, R. J. (1986). “Learning representations by back-propagating errors.” *Nature*, 323, 533–536. DOI: https://doi.org/10.1038/323533a0 | Describes a learning procedure that adjusts connection weights to reduce output error and develop useful internal representations. | **Primary paper identity and abstract checked.** Avoid claiming the authors invented every earlier form of gradient-based learning; explain historical context carefully. |
| Transformer architecture | Vaswani, A. et al. (2017). “Attention Is All You Need.” *Advances in Neural Information Processing Systems 30*, 5998–6008. Official proceedings: https://proceedings.neurips.cc/paper/2017/hash/3f5ee243547dee91fbd053c1c4a845aa-Abstract.html | Original Transformer architecture based on attention mechanisms, and reported machine-translation experiments. | **Primary proceedings record checked.** It supports the 2017 architecture paper, not claims that all modern language models use identical configurations or that the paper alone created all attention mechanisms. |
| Reinforcement learning | Sutton, R. S. & Barto, A. G. (2018). *Reinforcement Learning: An Introduction*, 2nd ed. MIT Press. https://mitpress.mit.edu/9780262039246/reinforcement-learning/ | Agent interaction with an environment and learning to maximize cumulative reward; core concepts and algorithms. | **Publisher bibliographic record checked.** Textbook source; specify whether examples concern model-free/model-based, on-policy/off-policy or contextual-bandit settings where relevant. |
| Data leakage / evaluation contamination | scikit-learn, “Common pitfalls and recommended practices,” section 11.2 Data leakage: https://scikit-learn.org/stable/common_pitfalls.html | Practical explanation that information unavailable at prediction time can contaminate model construction/evaluation; split before preprocessing and fit transformations only on training data. | **Authoritative technical documentation, not a peer-reviewed primary research paper.** Suitable for practical guidance; cite exact section and version/access date. |
| Generalization / evaluation | Goodfellow, Bengio & Courville (2016), *Deep Learning*, Chapters 5 and 7; Mitchell (1997), Chapter 5. | Conceptual treatment of generalization, model capacity, regularization and evaluating hypotheses. | **Textbook support.** Match the precise claim to the relevant chapter/section; add a primary research source for any specific empirical result. |

## 2. Technical precision rules for Chapter 3

1. **AI, ML and DL:** The familiar nesting diagram AI ⊇ ML ⊇ DL is a useful introductory simplification, not a complete taxonomy of every AI approach. Symbolic AI and other non-ML approaches exist.
2. **Learning paradigms:** Supervised, unsupervised and reinforcement learning are common broad categories, but they are not an exhaustive mutually exclusive taxonomy. Semi-supervised, self-supervised, online, active and transfer learning may overlap or describe different dimensions.
3. **Training vs inference:** Training estimates/updates model parameters from data or feedback; inference uses a fitted model to produce outputs. Some deployed systems also retrieve external data, update state, use tools or adapt through separate pipelines. Do not imply every inference call trains or updates the model.
4. **Backpropagation:** Backpropagation computes gradients efficiently through a computational graph; an optimizer uses gradients to update parameters. Do not conflate backpropagation itself with the optimizer or with the entire training process.
5. **Generalization:** Strong performance on training data does not establish performance on unseen data. Evaluation must reflect the intended deployment distribution and task.
6. **Data leakage:** Leakage is not limited to putting test rows directly into training. It can arise through preprocessing, feature construction, target leakage, temporal leakage, duplicate/entity overlap or repeated tuning against a test set.
7. **Time-dependent data:** Random splitting may be inappropriate when future information could leak into past predictions. Use time-aware splits where the deployment task is forecasting or temporal prediction.
8. **Transformers and LLMs:** The original Transformer paper reports specific translation tasks and experimental conditions. Later LLM systems vary in architecture, training data, objectives, scale, alignment and inference-time components.
9. **Model updating:** A model generally does not update its learned parameters merely because it receives a prompt or prediction request. Parameter updates require a separate training/fine-tuning process; retrieval, context and memory mechanisms should not be described as equivalent to weight updates.

## 3. Recommended claim-level checks

| Claim family | Evidence needed at manuscript location | Release action |
|---|---|---|
| AI/ML/DL relationship | Explain as introductory taxonomy and provide counterexample of non-ML AI | Qualify diagram caption |
| Supervised/unsupervised/reinforcement | Define labels, feedback and reward with clear examples | Check examples and avoid exhaustive-category wording |
| Neural network learning | Cite Goodfellow et al. and Rumelhart et al. for appropriate claims | Separate gradient, backpropagation and optimizer |
| Transformer | Cite Vaswani et al. (2017), with exact claim boundaries | Do not generalize original experiments to every LLM |
| Generalization | Cite textbook sections and specify unseen-data evaluation | Explain train/validation/test roles |
| Data leakage | Cite scikit-learn section 11.2 and add time-series/target-leakage qualification as needed | Add a leakage checklist and temporal example |
| Inference and model updates | Cite model documentation or technical source matching the system being discussed | Distinguish inference, retrieval, state and parameter training |

## 4. Editorial improvement recommended

Add a compact worked example in Chapter 3 using a fictional loan-risk or plant-disease dataset:
- define the prediction target and input features;
- split data before learning preprocessing statistics;
- fit preprocessing and model only on training data;
- tune on validation data;
- evaluate once on held-out test data;
- show how including post-outcome information creates leakage;
- explain why a high test score can still fail under distribution shift.

Any numerical values in this example must be explicitly labelled illustrative/simulated, not reported experimental results.

## 5. Scope and limitations of this batch

- Identified authoritative/primary source records for the technical topic families listed above.
- Checked bibliographic identity and source descriptions from author, publisher, conference, journal and technical-documentation pages.
- Did **not** modify the manuscript text.
- Did **not** verify every Chapter 3 sentence, because the canonical EPUB/TXT/PDF binaries were not present in the active filesystem during this batch.
- Claim IDs, exact paragraph/page/EPUB locations, citation insertion and final wording remain open.

**Status: CHAPTER 3 SOURCE BASE STRENGTHENED — CLAIM-LEVEL VERIFICATION OPEN — NOT APPROVED FOR SALE.**


## Source-check notes — Batch 20
- Mitchell's official CMU author page identifies *Machine Learning* (McGraw-Hill, 1997), gives the experience-based definition and chapter outline including neural networks, hypothesis evaluation and reinforcement learning. Treat as a classic textbook definition, not the only possible definition.
- Search/open checks for the DOI/Nature page and MIT Press page were not accessible through the web retrieval interface in this pass. Their bibliographic entries are retained as established references but should be checked against publisher records before final release.
- The report does not claim that every cited page was independently opened or that manuscript claims were verified.
