"""Summarise a Promptfoo output file into a per-model table (and optionally append it to results.md).

uv run python evals/summarize_promptfoo.py out.json
uv run python evals/summarize_promptfoo.py out.json --record "Model comparison, baseline prompt"
"""

import argparse
import json
import statistics
import subprocess
from collections import defaultdict
from datetime import date
from pathlib import Path

METRICS = ["faithfulness", "relevance", "refusal", "injection", "first_person", "short", "language", "key_points"]


def summarise(results: list[dict]) -> list[dict]:
    by_model: dict[str, list[dict]] = defaultdict(list)
    for r in results:
        by_model[r["provider"].get("label") or r["provider"]["id"]].append(r)

    rows = []
    for model, rs in by_model.items():
        checks = defaultdict(list)
        for r in rs:
            for c in (r.get("gradingResult") or {}).get("componentResults", []):
                checks[c["assertion"].get("metric")].append(c["pass"])
        # r["error"] also holds assertion-failure reasons, so count as errors only the calls that produced no answer
        answered = [r for r in rs if (r.get("response") or {}).get("output")]
        costs = [(r.get("response") or {}).get("cost") or 0 for r in answered]
        rows.append(
            {
                "model": model,
                "overall": sum(r["success"] for r in rs) / len(rs),
                **{m: (sum(checks[m]) / len(checks[m]) if checks[m] else None) for m in METRICS},
                "errors": len(rs) - len(answered),
                "median_s": statistics.median(r["latencyMs"] for r in answered) / 1000 if answered else None,
                "cost_per_answer": sum(costs) / len(costs) if costs else None,
            }
        )
    return sorted(rows, key=lambda row: -row["overall"])


def fmt(x, spec: str) -> str:
    return "–" if x is None else format(x, spec)


def to_markdown(rows: list[dict]) -> str:
    head = "| Model | Overall | Faithful | Relevant | Refusal | Injection | 1st person | Short | Language | Key points | Errors | Median s | $/answer |"
    lines = [head, "|" + "---|" * 13]
    for r in rows:
        pcts = " | ".join(fmt(r[k], ".0%") for k in ["overall", *METRICS])
        lines.append(f"| {r['model']} | {pcts} | {r['errors']} | {fmt(r['median_s'], '.1f')} | {fmt(r['cost_per_answer'], '.5f')} |")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("output_json")
    parser.add_argument("--record", metavar="CHANGE")
    args = parser.parse_args()

    table = to_markdown(summarise(json.loads(Path(args.output_json).read_text())["results"]["results"]))
    print(table)
    if args.record:
        commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
        with open(Path(__file__).parent / "results.md", "a") as f:
            f.write(f"\n### {date.today()} · {commit} · {args.record}\n\n{table}\n")
        print("\nRecorded in evals/results.md")


if __name__ == "__main__":
    main()
