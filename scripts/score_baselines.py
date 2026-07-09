"""
score_baselines.py — Score baseline responses and produce per-logic comparison
tables with Wilson confidence intervals.

Uses same scoring logic as non-classical-logics/benchmark_data/score_llm.py:
question-aligned gold from formalis verifiers.

USAGE
    python scripts/score_baselines.py
    python scripts/score_baselines.py --responses results/some_model_responses.json
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SCENARIOS = ROOT / "benchmark_data" / "our_scenarios.patched.json"
DEFAULT_GOLD = ROOT / "benchmark_data" / "gold_labels.json"
RESULTS_DIR = ROOT / "results"


def wilson_ci(correct: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (0.0, 1.0)
    p = correct / n
    z2 = z * z
    denom = 1 + z2 / n
    centre = (p + z2 / (2 * n)) / denom
    half = (z * ((p * (1 - p) / n + z2 / (4 * n * n)) ** 0.5)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


LOGIC_KEY = {"paraconsistent_LP": "paraconsistent", "intuitionistic": "intuitionistic"}
USE_FORMALIS = {"linear_temporal_logic", "deontic_SDL",
                "epistemic_default", "fuzzy_lukasiewicz"}


def score_responses(responses, scen, gold):
    by_model = defaultdict(list)
    for r in responses:
        by_model[r["model"]].append(r)

    results = {}
    for model_id, model_responses in sorted(by_model.items()):
        acc = defaultdict(lambda: [0, 0])
        conf_right, conf_wrong = [], []

        for r in model_responses:
            sc = scen.get(r["item_id"])
            if not sc:
                continue
            lg = sc["logic"]
            exp = r.get("expected")

            if lg in LOGIC_KEY:
                g = exp.get(LOGIC_KEY[lg]) if isinstance(exp, dict) else None
            elif lg in USE_FORMALIS:
                if r["item_id"] not in gold or gold[r["item_id"]] == "undecided":
                    continue
                g = gold[r["item_id"]]
            else:
                continue
            if g is None:
                continue

            ok = r["verdict"] == g
            acc[lg][0] += ok
            acc[lg][1] += 1
            c = r.get("confidence")
            if c is not None:
                (conf_right if ok else conf_wrong).append(c)

        results[model_id] = {
            "acc": dict(acc),
            "conf_right": conf_right,
            "conf_wrong": conf_wrong,
        }
    return results


def print_comparison(results):
    all_logics = sorted({lg for r in results.values() for lg in r["acc"]})
    models = sorted(results.keys())
    short = {m: m.split("/")[-1] for m in models}

    col_w = max((len(s) for s in short.values()), default=14) + 2
    col_w = max(col_w, 14)
    header = f"{'Logic':<24s}" + "".join(f"{short[m]:>{col_w}s}" for m in models)

    print("\n" + "=" * len(header))
    print("Phase 1 Baseline — Per-Logic Accuracy Comparison")
    print("=" * len(header))
    print(header)
    print("-" * len(header))

    totals = {m: [0, 0] for m in models}
    for lg in all_logics:
        row = f"{lg:<24s}"
        for m in models:
            c, n = results[m]["acc"].get(lg, [0, 0])
            totals[m][0] += c
            totals[m][1] += n
            row += f"{100*c/n:>{col_w-1}.1f}%" if n > 0 else f"{'--':>{col_w}s}"
        print(row)

    print("-" * len(header))
    row = f"{'OVERALL':<24s}"
    for m in models:
        c, n = totals[m]
        row += f"{100*c/n:>{col_w-1}.1f}%" if n > 0 else f"{'--':>{col_w}s}"
    print(row)

    # Confidence
    print(f"\n{'Confidence':24s}" + "".join(f"{short[m]:>{col_w}s}" for m in models))
    print("-" * len(header))
    for label, key in [("  correct", "conf_right"), ("  wrong", "conf_wrong")]:
        row = f"{label:24s}"
        for m in models:
            vals = results[m][key]
            row += f"{sum(vals)/len(vals):>{col_w}.2f}" if vals else f"{'--':>{col_w}s}"
        print(row)

    # Per-model Wilson CI detail
    for m in models:
        print(f"\n--- {m} ---")
        print(f"{'logic':24s} {'acc':>7s}   {'n':>7s}   95% CI (Wilson)")
        print("-" * 62)
        tc, tn = 0, 0
        for lg in all_logics:
            c, n = results[m]["acc"].get(lg, [0, 0])
            tc += c; tn += n
            if n > 0:
                lo, hi = wilson_ci(c, n)
                print(f"{lg:24s} {100*c/n:6.1f}%   {c:>3d}/{n:<3d}   [{100*lo:4.1f}%, {100*hi:5.1f}%]")
        if tn > 0:
            lo, hi = wilson_ci(tc, tn)
            print(f"{'OVERALL':24s} {100*tc/tn:6.1f}%   {tc:>3d}/{tn:<3d}   [{100*lo:4.1f}%, {100*hi:5.1f}%]")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--responses", default=None,
                        help="Single response file, or omit to score all in results/")
    parser.add_argument("--scenarios", default=str(DEFAULT_SCENARIOS))
    parser.add_argument("--gold", default=str(DEFAULT_GOLD))
    parser.add_argument("--include-claude", action="store_true",
                        help="Include Claude responses from benchmark_data/")
    parser.add_argument("--output", default=None)
    args = parser.parse_args()

    scen = {x["id"]: x for x in json.loads(Path(args.scenarios).read_text(encoding="utf-8"))}
    gold = {k: v["gold_verdict"]
            for k, v in json.loads(Path(args.gold).read_text(encoding="utf-8")).items()}

    all_resp = []
    if args.responses:
        all_resp = json.loads(Path(args.responses).read_text(encoding="utf-8"))
    else:
        for f in sorted(RESULTS_DIR.glob("*_responses.json")):
            data = json.loads(f.read_text(encoding="utf-8"))
            all_resp.extend(data)
            print(f"Loaded {len(data)} from {f.name}")

    if args.include_claude:
        claude_path = ROOT / "benchmark_data" / "llm_responses_full.json"
        if claude_path.exists():
            claude = json.loads(claude_path.read_text(encoding="utf-8"))
            all_resp.extend(claude)
            print(f"Loaded {len(claude)} Claude responses")

    if not all_resp:
        print("No responses found. Run run_baselines.py first.")
        return

    results = score_responses(all_resp, scen, gold)
    print_comparison(results)

    if args.output:
        out = {}
        for m, r in results.items():
            out[m] = {
                "per_logic": {
                    lg: {"correct": c, "total": n, "accuracy": round(c/n, 4) if n else 0}
                    for lg, (c, n) in r["acc"].items()
                },
            }
        Path(args.output).write_text(json.dumps(out, indent=2), encoding="utf-8")
        print(f"\nSaved to {args.output}")


if __name__ == "__main__":
    main()
