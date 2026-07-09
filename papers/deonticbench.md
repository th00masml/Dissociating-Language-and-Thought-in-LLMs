# DeonticBench: A Benchmark for Reasoning over Rules

**arXiv:** 2604.04443 (Apr 2026)

## What it is

Benchmark of **6,232 tasks** across U.S. federal taxes, airline baggage policies, immigration, and housing law. Tests deontic reasoning: obligations, permissions, prohibitions under explicit rules.

## Key results

- Best frontier LLM performance: only **44.4%** on hard subsets (SARA Numeric) and **46.6 macro-F1** on Housing
- Increased reasoning effort does NOT consistently improve performance
- SFT + RL for symbolic program generation improves Prolog quality but still fails reliably

## Follow-up: DAR (Deontic Agentic Reasoning, June 2026)

arXiv 2606.05009 — agentic harnesses improve frontier models but **degrade weaker models** on the same tasks.

## Contrast with our findings

Our benchmark shows **100% deontic accuracy** for Claude Sonnet on 15 SDL scenarios. The discrepancy:
- Our scenarios test basic SDL (forbidden => obligated-not, permission logic)
- DeonticBench tests complex real-world rule application with numerical reasoning
- Suggests our deontic finding is about SDL competence specifically, not general normative reasoning

## Relevance

- Validates that deontic reasoning is a distinct and challenging capability
- Our cross-logic design (7 logics, same model) offers a different angle than single-logic deep benchmarks
- Useful for positioning: we measure breadth across logics, they measure depth within deontic
