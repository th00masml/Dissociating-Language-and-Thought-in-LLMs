# MathConstruct: Challenging LLM Reasoning with Constructive Proofs

**arXiv:** 2502.10197 (Feb 2025)

## What it is

Benchmark of **121 problems** from math competitions requiring "constructive proofs" — meaning the model must explicitly build a mathematical object satisfying given constraints.

**State-of-the-art LLMs solve only 60%.**

## Key distinction from our work

"Constructive" here means **math-competition constructive** (build an object with properties), NOT **intuitionistic-logic constructive** (reject non-constructive principles like LEM/DNE).

These are completely different meanings of "constructive":
- MathConstruct: "Construct a graph with 7 vertices where..."
- Our benchmark: "Does `p v ~p` hold without a constructive witness for p or ~p?"

## Relevance

- Confirms LLMs struggle with construction tasks (supports our hypothesis)
- But does NOT test the specific classical-vs-intuitionistic bias we measure
- No overlap with our experimental design
- Useful as related work citation, not as direct comparison
