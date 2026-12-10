# at_a_glance_scores

One of the eval's three evaluators (the others are `compare_models` and
`explain_deficit_difference`, in the folders beside this one). It scores how far the agent's At a Glance figures
are from CBO's. It fetches nothing and calls no model: CBO's figures are the
example's reference output, read from cbo.gov when the dataset was built
(`evals/cbo/dataset/sync_dataset.py`).

The experiment does not run it for now: `run_experiment` runs
`explain_deficit_difference` alone.

## What a run gets

Three scores per row of the box (`direct_spending`, `revenues`, `deficit`,
`spending_subject_to_appropriation`), in millions of dollars over the
longest period CBO gives:

- `<row>_agent`: the agent's amount.
- `<row>_cbo`: CBO's amount.
- `<row>_error`: the agent's less CBO's.

A run that failed gets no scores.

## Reading the scores

- A row CBO gives no figure for in any column has no scores.
- CBO usually prints "not estimated" for ten years of spending subject to
  appropriation, so that row is mostly scored over five.
- CBO's columns are not always one, five and ten years: a box headed 2026,
  2026-2031 and 2026-2036 covers six and eleven. The agent's are always its
  first year, first five and first ten, so check the headings in
  `at_a_glance` (from `compare_models`) before reading an error.
- An asterisk in CBO's box is stored as 0, which loses its sign.

Its tests are in `tests/evals/cbo/judges/at_a_glance_scores/`.
