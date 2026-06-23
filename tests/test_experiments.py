"""Smoke tests that each experiment runs and yields the expected headline."""

from experiments.exp_01_detection_accuracy import run as run_detection
from experiments.exp_02_boundary_cases import run as run_boundary
from experiments.exp_03_action_distribution import run as run_actions


def test_exp01_llm_beats_rules():
    rows = {r["strategy"]: r for r in run_detection()}
    assert rows["llm"]["accuracy"] == 1.0
    assert rows["rules"]["accuracy"] < rows["llm"]["accuracy"]


def test_exp02_llm_perfect_boundary():
    rows = {r["strategy"]: r for r in run_boundary()}
    assert rows["llm"]["boundary_accuracy"] == 1.0


def test_exp03_distribution_sums_to_dataset():
    rows = run_actions()
    assert sum(r["count"] for r in rows) == 18
