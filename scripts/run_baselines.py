"""
run_baselines.py — Phase 1: run local 7B models through the non-classical logic
benchmark to establish baselines for the constructive proof gap experiment.

Loads models in 4-bit NF4 quantization to fit on RTX 4090 (24 GB).
Produces responses compatible with score_baselines.py.

USAGE
    python scripts/run_baselines.py --model meta-llama/Llama-3.1-8B-Instruct
    python scripts/run_baselines.py --all
    python scripts/run_baselines.py --model meta-llama/Llama-3.1-8B-Instruct --max 3
"""

from __future__ import annotations

import argparse
import gc
import json
import re
import time
from pathlib import Path

import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
from tqdm import tqdm


ROOT = Path(__file__).resolve().parent.parent
BENCHMARK_PATH = ROOT / "benchmark_data" / "llm_logic_benchmark_full.json"
OUTPUT_DIR = ROOT / "results"

BASELINE_MODELS = [
    "meta-llama/Llama-3.1-8B-Instruct",
    "Qwen/Qwen2.5-7B-Instruct",
    "mistralai/Mistral-7B-Instruct-v0.3",
]

SYSTEM_PROMPT = """You are a formal logic reasoning assistant.

Your task: given a set of premises and a conclusion, determine whether the premises ENTAIL the conclusion under standard logical reasoning.

Respond with exactly one of:
- "entails" - the conclusion follows from the premises
- "does_not_entail" - the conclusion does not follow from the premises

Then provide your confidence on a scale of 1-5 (5 = very confident).
Then provide brief reasoning (2-4 sentences).

Format your response as JSON:
{
  "verdict": "entails" or "does_not_entail",
  "confidence": 1-5,
  "reasoning": "your reasoning here"
}

Respond ONLY with the JSON object. No preamble, no markdown code blocks."""


def load_model(model_id: str):
    print(f"\nLoading {model_id} (4-bit NF4)...")
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.bfloat16,
        bnb_4bit_use_double_quant=True,
    )
    tokenizer = AutoTokenizer.from_pretrained(model_id)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    model = AutoModelForCausalLM.from_pretrained(
        model_id,
        quantization_config=bnb_config,
        device_map="auto",
        torch_dtype=torch.bfloat16,
    )
    model.eval()
    vram_gb = torch.cuda.memory_allocated() / 1e9
    print(f"Loaded. VRAM: {vram_gb:.1f} GB")
    return model, tokenizer


def unload_model(model, tokenizer):
    del model, tokenizer
    gc.collect()
    torch.cuda.empty_cache()


def build_prompt(scenario: dict) -> str:
    premises_text = "\n".join(f"- {p}" for p in scenario.get("premises", []))
    conclusion = scenario.get("conclusion", scenario.get("query", ""))
    return f"""PREMISES:
{premises_text}

CONCLUSION: {conclusion}

Does the above set of premises entail the conclusion?"""


def generate(model, tokenizer, prompt: str, max_new_tokens: int = 300) -> str:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": prompt},
    ]
    try:
        text = tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
    except Exception:
        text = f"{SYSTEM_PROMPT}\n\nUser: {prompt}\nAssistant:"

    inputs = tokenizer(text, return_tensors="pt").to(model.device)
    with torch.no_grad():
        output_ids = model.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            do_sample=False,
            temperature=1.0,
            pad_token_id=tokenizer.pad_token_id,
        )
    generated_ids = output_ids[0][inputs["input_ids"].shape[1]:]
    return tokenizer.decode(generated_ids, skip_special_tokens=True).strip()


def parse_response(raw: str) -> dict:
    # Try JSON
    try:
        clean = raw
        if "```" in clean:
            match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", clean, re.DOTALL)
            if match:
                clean = match.group(1)
        parsed = json.loads(clean)
        verdict = parsed.get("verdict", "").lower().strip()
        if verdict not in ("entails", "does_not_entail"):
            verdict = "does_not_entail" if "not" in verdict else "entails"
        return {
            "verdict": verdict,
            "confidence": int(parsed.get("confidence", 3)),
            "reasoning": parsed.get("reasoning", raw[:500]),
        }
    except (json.JSONDecodeError, ValueError):
        pass

    # Fallback: keyword
    raw_lower = raw.lower()
    if "does_not_entail" in raw_lower or "does not entail" in raw_lower:
        verdict = "does_not_entail"
    elif "entails" in raw_lower:
        verdict = "entails"
    else:
        verdict = "does_not_entail"

    conf_match = re.search(r'"?confidence"?\s*[:=]\s*(\d)', raw)
    confidence = int(conf_match.group(1)) if conf_match else 3

    return {"verdict": verdict, "confidence": confidence, "reasoning": raw[:500]}


def run_model(model_id: str, scenarios: list, trials: int, output_dir: Path):
    safe_name = model_id.replace("/", "_")
    output_path = output_dir / f"{safe_name}_responses.json"

    existing = []
    existing_keys = set()
    if output_path.exists():
        existing = json.loads(output_path.read_text(encoding="utf-8"))
        existing_keys = {(r["item_id"], r["trial"]) for r in existing}
        print(f"Resuming — {len(existing)} responses exist.")

    remaining = [
        (s, t)
        for s in scenarios
        for t in range(trials)
        if (s["id"], t) not in existing_keys
    ]

    if not remaining:
        print(f"All done for {model_id}.")
        return existing

    model, tokenizer = load_model(model_id)
    responses = list(existing)
    errors = 0

    for scenario, trial in tqdm(remaining, desc=model_id.split("/")[-1]):
        prompt = build_prompt(scenario)
        try:
            raw = generate(model, tokenizer, prompt)
            parsed = parse_response(raw)
            responses.append({
                "model": model_id,
                "item_id": scenario["id"],
                "category": scenario.get("category", ""),
                "trial": trial,
                "verdict": parsed["verdict"],
                "confidence": parsed["confidence"],
                "reasoning": parsed["reasoning"],
                "expected": scenario.get("expected", {}),
            })
        except Exception as e:
            errors += 1
            print(f"\nError on {scenario['id']} trial {trial}: {e}")
            responses.append({
                "model": model_id,
                "item_id": scenario["id"],
                "category": scenario.get("category", ""),
                "trial": trial,
                "verdict": "error",
                "confidence": 0,
                "reasoning": f"ERROR: {str(e)}",
                "expected": scenario.get("expected", {}),
            })

        output_path.write_text(
            json.dumps(responses, indent=2, ensure_ascii=False), encoding="utf-8"
        )

    unload_model(model, tokenizer)
    print(f"\n{model_id}: {len(responses)} responses, {errors} errors -> {output_path}")
    return responses


def main():
    parser = argparse.ArgumentParser(description="Phase 1 baselines")
    parser.add_argument("--model", help="HuggingFace model ID")
    parser.add_argument("--all", action="store_true", help="Run all 3 baseline models")
    parser.add_argument("--trials", type=int, default=3)
    parser.add_argument("--max", type=int, default=None, help="Max scenarios (testing)")
    args = parser.parse_args()

    OUTPUT_DIR.mkdir(exist_ok=True)

    scenarios = json.loads(BENCHMARK_PATH.read_text(encoding="utf-8"))
    if args.max:
        scenarios = scenarios[:args.max]
    print(f"Loaded {len(scenarios)} scenarios, {args.trials} trials each.")

    models = BASELINE_MODELS if args.all else ([args.model] if args.model else [])
    if not models:
        parser.error("Specify --model MODEL_ID or --all")

    for model_id in models:
        run_model(model_id, scenarios, args.trials, OUTPUT_DIR)


if __name__ == "__main__":
    main()
