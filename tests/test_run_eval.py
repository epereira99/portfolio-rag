import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("run_eval", Path(__file__).parents[1] / "evals" / "run_eval.py")
run_eval = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run_eval)


def test_recall_counts_distinct_expected_docs():
    assert run_eval.recall_at_k(["a", "b"], ["a", "a", "c"]) == 0.5
    assert run_eval.recall_at_k(["a"], ["c", "a"]) == 1.0
    assert run_eval.recall_at_k(["a"], ["c"]) == 0.0


def test_reciprocal_rank_uses_first_expected_hit():
    assert run_eval.reciprocal_rank(["a", "b"], ["c", "b", "a"]) == 0.5
    assert run_eval.reciprocal_rank(["a"], ["a"]) == 1.0
    assert run_eval.reciprocal_rank(["a"], ["b", "c"]) == 0.0


def test_all_eval_scripts_load():
    # promptfoo loads these outside pytest; a syntax error there would only show up mid-eval
    for name in ["promptfoo_tests", "promptfoo_provider", "summarize_promptfoo"]:
        spec = importlib.util.spec_from_file_location(name, Path(__file__).parents[1] / "evals" / f"{name}.py")
        spec.loader.exec_module(importlib.util.module_from_spec(spec))
