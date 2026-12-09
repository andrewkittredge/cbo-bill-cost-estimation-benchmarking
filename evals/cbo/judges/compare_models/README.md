# compare_models

Sets the At a Glance box of CBO's estimate beside the agent's. This is all
the eval scores: Claude copies CBO's figures off its estimate, and the
scores are worked out in code.

## What it does

1. Claude is sent what the agent was asked and the URL of CBO's estimate.
   It is not shown the agent's table.
2. Claude fetches CBO's estimate with a fetch tool allowed on cbo.gov only
   (`FETCH_TOOL`). The agent's block list does not apply here.
3. Claude answers with a `Comparison`: the box's first fiscal year and its
   four rows, each over the first year, the first five and the first ten (a
   `GlanceRow`). An asterisk is 0; "not estimated" is null.
4. The agent's amounts are its own `Glance`, the run's output.

## The scores

| Key | What it is |
|---|---|
| `at_a_glance` | No score. Its comment is the two boxes side by side, as markdown. |
| `error_direct_spending` | The agent's amount less CBO's, in millions of dollars, for that row of At a Glance. |
| `error_revenues` | The same, for revenues. |
| `error_deficit` | The same, for the increase or decrease in the deficit. |
| `error_spending_subject_to_appropriation` | The same, for spending subject to appropriation. |

Each error is over the longest period CBO gives a figure for: ten
years, else five, else the first year. Its comment has the two amounts and
the period. A row CBO gives no figure for has no score. CBO usually gives spending
subject to appropriation as "not estimated" over ten years, so that row is
mostly scored over five.

Things to keep in mind when reading the scores:

- The periods are counted from each estimate's own first fiscal year. If the
  agent's differs from CBO's, an error compares different years; the
  comparison's column headings show both.
- "not estimated" in a CBO column also stands for a figure Claude could not
  read.
- The box's five yes-or-no answers are not compared.
- When Claude could not read CBO's estimate, there are no scores, only
  `at_a_glance`'s comment saying why. A run that failed gets none at all.

## Files

| File | What it holds |
|---|---|
| `compare_models.py` | `compare_models`, the evaluator LangSmith calls |
| `fetch_tool.py` | `FETCH_TOOL`, Claude's cbo.gov-only web fetch |
| `comparison.py` | `Comparison`, the form of Claude's answer, made of `glance_row.py` |
| `glance_errors.py` | `glance_errors`, the four error scores |
| `comparison_markdown.py` | `comparison_markdown`, which fills the template |
| `comparison.md.jinja` | The comparison's layout: the At a Glance table |
| `../../markdown/` | Shared with the run's own page: the template loader and its `amount` and `cell` filters |
| `instructions.md` | Claude's system prompt |
| `prompt.md` | The message that gives it the request and CBO's URL |

Claude may make 4 API requests (`REQUESTS`). Its tests are in
`tests/evals/cbo/judges/compare_models/`.
