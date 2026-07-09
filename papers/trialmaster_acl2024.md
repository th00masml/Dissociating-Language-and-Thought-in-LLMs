# Learn from Failure: Fine-Tuning LLMs with Trial-and-Error Data for Intuitionistic Propositional Logic Proving

**Authors:** An et al.
**Venue:** ACL 2024 (main conference)
**arXiv:** 2404.07382

## What they did

- Fine-tuned **Llama-2-7B** on **200,000 intuitionistic propositional logic (IPC) theorems** formalized in Lean
- Key innovation: trained on both successful AND failed proof search paths (model: **TrialMaster**)
- The PropL dataset contains atoms, conjunction, disjunction, implication, and constants — propositional only, no quantifiers
- Hardware: **2x A100 GPUs**, single epoch, lr=2e-5, batch size 4

## Results

| Configuration | OOD Success Rate |
|---|---|
| TrialMaster (trial-and-error) | **88.7%** |
| Baseline (correct paths only) | 59.3% |
| DFS best (t=1.8, N=10) | 88.4% |
| In-distribution | 100% |

TrialMaster solves more unseen theorems with fewer Lean tactic calls.

## What they did NOT do (our gap)

1. **Only formal tactic generation in Lean** — never tested whether the model *understands* intuitionistic logic in natural language
2. **No classical-vs-intuitionistic trade-off measured** — never checked if IPC training degrades classical reasoning
3. **Propositional only** — no first-order, no constructive witness requirements
4. **No natural language reasoning** — purely formal (Lean tactic prediction)

## Relevance to our experiment

Their PropL dataset (200k IPC theorems) is a candidate training source for Phase 2. But we test a fundamentally different question: does formal proof training transfer to NL reasoning about intuitionistic validity?

## Limitations they state

- Prompt length capped at 1500 tokens (some proofs truncated)
- Not evaluated on general mathematical theorems
- Future work suggests investigating transfer to broader theorem-proving settings
