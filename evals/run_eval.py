"""Retrieval eval: recall@5 and MRR over the golden set (no LLM calls, free to run).

uv run python evals/run_eval.py                       # print results
uv run python evals/run_eval.py --record "baseline"   # also append a row to evals/results.md
"""

import argparse
import subprocess
from collections import defaultdict
from datetime import date
from pathlib import Path

import yaml

from portfolio_rag.config import settings
from portfolio_rag.retrieval import retrieve

HERE = Path(__file__).parent


def recall_at_k(expected: list[str], ranked_docs: list[str]) -> float:
    """Share of the expected documents that appear anywhere in the retrieved chunks."""
    return len(set(expected) & set(ranked_docs)) / len(expected)


def reciprocal_rank(expected: list[str], ranked_docs: list[str]) -> float:
    """1 / position of the first chunk from an expected document; 0 if none was retrieved."""
    return next((1 / i for i, d in enumerate(ranked_docs, 1) if d in expected), 0.0)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--record", metavar="CHANGE", help="append a row to results.md describing this change")
    args = parser.parse_args()

    golden = [q for q in yaml.safe_load((HERE / "golden.yaml").read_text()) if q["expected_docs"]]
    by_cat: dict[str, list[tuple[float, float]]] = defaultdict(list)
    misses, section_hits = [], []
    for q in golden:
        chunks = retrieve(q["question"], k=settings.top_k)
        docs = [c["doc_id"] for c in chunks]
        r, rr = recall_at_k(q["expected_docs"], docs), reciprocal_rank(q["expected_docs"], docs)
        by_cat[q["category"]].append((r, rr))
        if r < 1:
            missing = sorted(set(q["expected_docs"]) - set(docs))
            misses.append(f"{q['id']}  recall {r:.2f}  missing {missing}  <- {q['question']}")
        if q.get("expected_sections"):
            # stricter than doc recall: the right document can be retrieved through the wrong section
            hit = any(c["heading_path"] in q["expected_sections"] for c in chunks)
            section_hits.append(hit)
            if not hit and r == 1:
                misses.append(f"{q['id']}  right doc, wrong section (wanted {q['expected_sections'][0]!r})  <- {q['question']}")

    rows = [(cat, len(v), sum(r for r, _ in v) / len(v), sum(rr for _, rr in v) / len(v)) for cat, v in by_cat.items()]
    all_scores = [s for v in by_cat.values() for s in v]
    recall = sum(r for r, _ in all_scores) / len(all_scores)
    mrr = sum(rr for _, rr in all_scores) / len(all_scores)

    print(f"{'category':12} {'n':>3} {'recall@' + str(settings.top_k):>9} {'MRR':>6}")
    for cat, n, r, rr in rows:
        print(f"{cat:12} {n:3} {r:9.2f} {rr:6.2f}")
    print(f"{'ALL':12} {len(all_scores):3} {recall:9.2f} {mrr:6.2f}")
    section = sum(section_hits) / len(section_hits)
    print(f"section hit@{settings.top_k}: {section:.2f} ({sum(section_hits)}/{len(section_hits)} questions with section labels)\n")
    print("Misses:" if misses else "No misses.", *misses, sep="\n  ")

    if args.record:
        commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
        per_cat = ", ".join(f"{cat} {r:.2f}" for cat, _, r, _ in rows)
        row = f"| {date.today()} | {commit} | {args.record} | {recall:.2f} | {mrr:.2f} | {section:.2f} | {per_cat} |"
        path = HERE / "results.md"
        lines = path.read_text().split("\n")
        # insert after the last row of the retrieval table (the first table in the file), not at the end
        last = next(i for i in range(len(lines)) if lines[i].startswith("| 20") and not lines[i + 1].startswith("| 20"))
        lines.insert(last + 1, row)
        path.write_text("\n".join(lines))
        print(f"\nRecorded in {HERE / 'results.md'}")


if __name__ == "__main__":
    main()
