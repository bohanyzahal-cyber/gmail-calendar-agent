"""Run all experiments and build a static HTML report at output/report.html."""

from __future__ import annotations

from experiments import (
    exp_01_detection_accuracy as e1,
    exp_02_boundary_cases as e2,
    exp_03_action_distribution as e3,
)
from experiments._common import OUTPUT, ensure_output


def _table(rows: list[dict]) -> str:
    if not rows:
        return ""
    cols = list(rows[0].keys())
    head = "".join(f"<th>{c}</th>" for c in cols)
    body = "".join("<tr>" + "".join(f"<td>{r[c]}</td>" for c in cols) + "</tr>" for r in rows)
    return f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"


def run() -> None:
    ensure_output()
    r1, r2, r3 = e1.run(), e2.run(), e3.run()
    html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>Meeting Scheduler Agent — Experiment Report</title>
<style>
  body {{ font-family: system-ui, Arial, sans-serif; margin: 2rem; max-width: 920px; color:#172b4d; }}
  table {{ border-collapse: collapse; margin: 1rem 0; }}
  th, td {{ border: 1px solid #ccc; padding: 6px 12px; text-align: center; }}
  th {{ background:#f4f5f7; }}
  img {{ max-width: 100%; border: 1px solid #eee; border-radius: 6px; }}
  h2 {{ margin-top: 2.2rem; }}
  .note {{ color:#5e6c84; }}
</style></head><body>
<h1>📧🗓️ Meeting Scheduler Agent — Experiment Report</h1>
<p class="note">Generated in <b>MOCK MODE</b> (deterministic). Dataset: 18 labeled emails across 5 behaviour categories.</p>

<h2>Experiment 1 — Detection accuracy (rules vs LLM vs hybrid)</h2>
<p>Does the email request a meeting? The naive rules baseline is fooled by promotions,
shipping notices and webinars that carry a date/time, and misses free-text invites.</p>
{_table(r1)}
<img src="detection_accuracy.png" alt="detection accuracy chart">

<h2>Experiment 2 — Boundary handling (needs_info vs actionable)</h2>
<p>Among meeting emails, is the request complete (date + time) or should the agent
ask for the missing detail instead of guessing?</p>
{_table(r2)}
<img src="boundary_cases.png" alt="boundary handling chart">

<h2>Experiment 3 — Action distribution</h2>
<p>The full agent over the whole inbox (one calendar slot pre-booked to force a conflict).</p>
{_table(r3)}
<img src="action_distribution.png" alt="action distribution chart">
</body></html>
"""
    (OUTPUT / "report.html").write_text(html, encoding="utf-8")
    print(f"Wrote report: {OUTPUT / 'report.html'}")


if __name__ == "__main__":
    run()
