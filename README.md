# The Constructive Proof Gap

**Does training on constructive proofs fix classical bias in LLM natural-language reasoning, or is the bias architectural?**

## Motivation

LLMs show near-perfect accuracy on deontic and fuzzy logic reasoning but only **10% on intuitionistic/constructive reasoning** — they systematically accept non-constructive principles (LEM, double-negation elimination) that intuitionistic logic rejects. This is the clearest measurable signal of classical bias in transformer-based models.

The existing literature has two disconnected threads:
1. **Formal theorem proving** (TrialMaster, Goedel-Prover) — LLMs fine-tuned to generate Lean/Coq tactics for intuitionistic proofs
2. **Natural-language logic benchmarks** — evaluating whether LLMs reason correctly under non-classical logics

**Nobody has connected them.** This project asks: if you fine-tune a 7B model on constructive proof data, does it fix the 10% intuitionistic accuracy in natural-language reasoning? And critically — does it hurt performance on other logics?

## Experiment design

### Phase 1 — Baselines (this phase)
Run Llama-3.1-8B, Qwen2.5-7B, and Mistral-7B through the 82-scenario non-classical logic benchmark (from the `non-classical-logics` sister repo). Record per-logic accuracy as pre-fine-tuning baselines.

### Phase 2 — QLoRA fine-tune
Fine-tune the best-performing baseline on constructive proof data:
- PropL 200k intuitionistic theorems (from TrialMaster / An et al.)
- NL-formatted "reject LEM / reject DNE" instruction pairs
- ~5-10k examples, QLoRA rank 16-64, single epoch on RTX 4090

### Phase 3 — Measure the trade-off
Run fine-tuned model on:
1. The 82-scenario benchmark across all 7 logics
2. Classical reasoning baselines (MMLU logic subset)

The 2x2 outcome matrix:

|  | Intuitionistic improves | Intuitionistic unchanged |
|---|---|---|
| **Classical preserved** | Additive skill — method paper | Negative result — why? |
| **Classical drops** | **Zero-sum trade-off — architectural finding** | Catastrophic forgetting |

## Key papers

- `papers/trialmaster_acl2024.md` — An et al., "Learn from Failure" (ACL 2024)
- `papers/mathconstruct.md` — MathConstruct benchmark (Feb 2025)
- `papers/deonticbench.md` — DeonticBench (Apr 2026)

## Hardware

- RTX 4090 (24 GB VRAM)
- 4-bit NF4 quantization for 7B models (~5 GB VRAM)
- QLoRA fine-tuning fits in ~18 GB VRAM

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

## Usage

```bash
# Phase 1: run baselines
python scripts/run_baselines.py --model meta-llama/Llama-3.1-8B-Instruct
python scripts/run_baselines.py --all

# Score results
python scripts/score_baselines.py
```

## Repository structure

```
phil/
  benchmark_data/          # Symlinked or copied from non-classical-logics repo
  papers/                  # Literature notes
  results/                 # Model outputs and scoring
  scripts/                 # Experiment scripts
  requirements.txt
  README.md
```

## Relation to non-classical-logics repo

This repo builds on the benchmark and formalis verifiers from `../non-classical-logics/`. The benchmark data is copied here for reproducibility. The sister repo contains the full Formalis verification pipeline, notebooks, and the original Claude Sonnet evaluation.
