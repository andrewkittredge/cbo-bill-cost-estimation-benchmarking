# compare_models

One of the eval's three evaluators (the others are `at_a_glance_scores` and
`explain_deficit_difference`, in the folders beside this one). It sets CBO's At a Glance figures beside the
agent's. It fetches nothing and calls no model: CBO's figures are the
example's reference output, read from cbo.gov when the dataset was built
(`evals/cbo/dataset/sync_dataset.py`).

The experiment does not run it for now: `run_experiment` runs
`explain_deficit_difference` alone.

## What a run gets

- `at_a_glance`: no score. Its comment is the two boxes side by side, as
  markdown: CBO's columns headed as its box prints them, the agent's by the
  years counted from its own first fiscal year.

A run that failed gets no feedback.

## Files

| File | What it holds |
|---|---|
| `compare_models.py` | The evaluator |
| `comparison_markdown.py`, `comparison.md.jinja` | The side-by-side table |
| `agent/models/markdown/` (at the repo root) | The template loader, its `amount` filter and the table's rows (`ROWS`) |

Its tests are in `tests/evals/cbo/judges/compare_models/`.
