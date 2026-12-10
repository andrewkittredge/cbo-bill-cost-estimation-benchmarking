# compare_models

The eval's one evaluator. It sets CBO's At a Glance figures beside the
agent's and scores how far apart they are. It fetches nothing and calls no
model: CBO's figures are the example's reference output, read from cbo.gov
when the dataset was built (`evals/cbo/dataset/sync_dataset.py`).

## What a run gets

- `at_a_glance`: no score. Its comment is the two boxes side by side, as
  markdown: CBO's columns headed as its box prints them, the agent's by the
  years counted from its own first fiscal year.
- Three scores per row of the box (`direct_spending`, `revenues`, `deficit`,
  `spending_subject_to_appropriation`), in millions of dollars over the
  longest period CBO gives:
  - `<row>_agent`: the agent's amount.
  - `<row>_cbo`: CBO's amount.
  - `<row>_error`: the agent's less CBO's.

A run that failed gets no feedback.

## Reading the scores

- A row CBO gives no figure for in any column has no scores.
- CBO usually prints "not estimated" for ten years of spending subject to
  appropriation, so that row is mostly scored over five.
- CBO's columns are not always one, five and ten years: a box headed 2026,
  2026-2031 and 2026-2036 covers six and eleven. The agent's are always its
  first year, first five and first ten, so check the headings in
  `at_a_glance` before reading an error.
- An asterisk in CBO's box is stored as 0, which loses its sign.

## Files

| File | What it holds |
|---|---|
| `compare_models.py` | The evaluator |
| `at_a_glance_scores.py` | The three scores per row |
| `comparison_markdown.py`, `comparison.md.jinja` | The side-by-side table |
| `../../markdown/` | The template loader, its `amount` filter and the table's rows (`ROWS`) |

Its tests are in `tests/evals/cbo/judges/compare_models/`.
