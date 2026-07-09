# Related work overview

## Directly relevant

| Paper | Venue | Key finding | Gap we fill |
|---|---|---|---|
| **TrialMaster** (An et al.) | ACL 2024 | Trial-and-error fine-tuning on 200k IPC theorems reaches 88.7% OOD on Lean tactic generation | Formal only, no NL reasoning, no cross-logic trade-off |
| **MathConstruct** | arXiv Feb 2025 | SOTA LLMs solve 60% of constructive math problems | "Constructive" = build objects, NOT intuitionistic logic |
| **DeonticBench** | arXiv Apr 2026 | Frontier LLMs reach 44.4% on hard deontic tasks | Single-logic depth; we measure 7-logic breadth |
| **DAR** | arXiv Jun 2026 | Agentic harnesses help frontier but hurt weak models on deontic | Supports our interest in model-size effects |
| **Logic-Parametric NLI** | arXiv Jan 2026 | Logic-internal strategies improve NLI; deontic/modal excel in ethical domains | Closest to our approach but no fine-tuning experiment |

## Background (cited in non-classical-logics repo)

| Paper | Key contribution |
|---|---|
| bAbI (Weston 2015) | Symbolic reasoning, now saturated |
| RuleTaker (Clark 2020) | Depth-5+ collapse in closed-world deduction |
| FOLIO (Han 2022) | First-order NL reasoning, SOTA 60-70% |
| ProntoQA (Saparov & He 2023) | Models mimic proof steps without understanding |
| Logic-LM (Pan 2023) | LLM + symbolic solver hybrid |
| LINC (Olausson 2023) | Neurosymbolic via Prolog, validates verifier-per-logic |
| Kadavath 2022 | LLM self-knowledge on factual tasks; calibration breaks on formal reasoning |

## Additional (found during search)

| Paper | arXiv | Relevance |
|---|---|---|
| LogicGraph | 2602.21044 | Multi-path logical reasoning benchmark with neuro-symbolic verification |
| Wason Selection + Deontic | 2603.06416 | Deontic conditional reasoning evaluation |
| Legal texts -> defeasible deontic | 2506.08899 | LLMs for deontic semantic analysis |
| DeepTheorem | 2505.23754 | Advancing LLM theorem proving |
| Goedel-Prover | — | 57.6% on MiniF2F with SFT on Lean |
| LeanProgress | 2502.17925 | Proof progress prediction for neural theorem proving |

## Our unique position

No existing work simultaneously:
1. Tests intuitionistic NL reasoning (not formal tactic generation)
2. Fine-tunes on constructive proof data
3. Measures cross-logic interference (7 logics)
4. Has sound gold labels from symbolic verifiers (formalis)
