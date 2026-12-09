# compare_models

Sets CBO's estimate beside the agent's, figure by figure. It does not mark
either: Claude copies CBO's figures off its estimate and matches the two
component by component, and the scores are worked out in code. How the
figures were reached is judged by `judge_method`, the other judge.

## What it does

1. Claude is sent what the agent was asked, the agent's estimate as JSON,
   and the URL of CBO's estimate.
2. Claude fetches CBO's estimate with the same cbo.gov-only fetch
   `judge_method` uses.
3. Claude answers with a `Comparison`:
   - CBO's At a Glance box: its first fiscal year and its four rows, each
     over the first year, the first five and the first ten (a `GlanceRow`).
     An asterisk is 0; "not estimated" is null.
   - One `Line` per component of CBO's estimate: CBO's label, its part of
     the budget, CBO's total and the fiscal years it covers, and the name of
     the agent's component that stands for the same effect, if any. Then one
     line per component of the agent's that matched nothing.
4. The agent's amounts are filled in from its estimate, never from Claude's
   copy of them.

## The scores

| Key | What it is |
|---|---|
| `lines_matched` | The share of CBO's components the agent's estimate has, from 0 to 1. A line matched to a name the agent's estimate lacks does not count. Its comment is the whole comparison as markdown. |
| `error_direct_spending` | The agent's amount less CBO's, in millions of dollars, for that row of At a Glance. |
| `error_revenues` | The same, for revenues. |
| `error_deficit` | The same, for the increase or decrease in the deficit. |
| `error_spending_subject_to_appropriation` | The same, for spending subject to appropriation. |

Each error is over the longest period both estimates give a figure for: ten
years, else five, else the first year. Its comment has the two amounts and
the period. A row with no period in common has no score, so spending subject
to appropriation is scored over five years at most: the agent's ten-year
amount is always "not estimated".

Things to keep in mind when reading the scores:

- The periods are counted from each estimate's own first fiscal year. If the
  agent's differs from CBO's, an error compares different years; the
  comparison's column headings show both.
- "not estimated" in a CBO column also stands for a figure Claude could not
  read.
- When Claude could not read CBO's estimate, there are no scores, only
  `lines_matched`'s comment saying why. A run that failed gets none at all.

## Files

| File | What it holds |
|---|---|
| `compare_models.py` | `compare_models`, the evaluator LangSmith calls |
| `comparison.py` | `Comparison`, the form of Claude's answer, made of `glance_row.py` and `line.py` |
| `glance_errors.py` | `glance_errors`, the four error scores |
| `comparison_markdown.py` | `comparison_markdown`, which fills the template |
| `comparison.md.jinja` | The comparison's layout: the At a Glance table and the components table |
| `amount_text.py` | The template's `amount` filter: an amount as CBO's tables print it (`*` under half a million dollars) |
| `cell.py` | The template's `cell` filter: a text made safe for a table's cell |
| `instructions.md` | Claude's system prompt |
| `prompt.md` | The message that gives it one estimate and CBO's URL |

Claude may make 4 API requests (`REQUESTS`). Its tests are in
`tests/evals/cbo/judges/compare_models/`.
