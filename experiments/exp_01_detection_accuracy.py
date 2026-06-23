"""Experiment 1 — meeting detection accuracy: rules vs LLM vs hybrid.

Measures (not assumes) how well each strategy decides is_meeting over the
labeled dataset. The rules baseline over-triggers on the promo/shipping/webinar
traps (precision drops) and misses keyword-free invites (recall drops).
"""

from __future__ import annotations

from experiments._common import OUTPUT, binary_metrics, ensure_output, grouped_bar, save_csv
from src.dataset import load_dataset
from src.fusion import STRATEGIES


def run() -> list[dict]:
    ensure_output()
    emails = load_dataset()
    y_true = [bool(e.gold_is_meeting) for e in emails]
    rows: list[dict] = []
    chart: dict[str, list[float]] = {}
    for name, fn in STRATEGIES.items():
        y_pred = [fn(e).is_meeting for e in emails]
        m = binary_metrics(y_true, y_pred)
        rows.append({"strategy": name,
                     **{k: (round(v, 3) if isinstance(v, float) else v) for k, v in m.items()}})
        chart[name] = [m["accuracy"], m["precision"], m["recall"], m["f1"]]
    save_csv(OUTPUT / "detection_accuracy.csv", rows,
             ["strategy", "accuracy", "precision", "recall", "f1", "tp", "fp", "fn", "tn"])
    grouped_bar(OUTPUT / "detection_accuracy.png",
                "Meeting detection: rules vs LLM vs hybrid",
                ["accuracy", "precision", "recall", "f1"], chart)
    return rows


if __name__ == "__main__":
    for r in run():
        print(r)
