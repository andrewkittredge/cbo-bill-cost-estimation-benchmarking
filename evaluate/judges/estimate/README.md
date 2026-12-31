# explain_estimate_difference

The eval's evaluator. It has Claude explain why the agent's total cost of
the bill differs from CBO's. The total cost (`total_cost`, in the repo's
`common/at_a_glance/`) is direct spending less revenues, plus spending subject to
appropriation, so a loss of revenues adds to it as an increase in spending
does. All three rows of At a Glance are read under one column, the longest
period CBO estimates all three over: ten years (the table's third column),
or five (its second) where CBO gives no amount for one of them over ten, as
it seldom does for spending subject to appropriation. No amount of another
column is added in. CBO's table and the agent's are added up in the same
way, the agent's in the column CBO's is. It calls a model: one Claude call per run (`chat_model`, on `MODEL`
whichever model the agent used), made by an openevals judge (`create_llm_as_judge`). It fetches nothing: the page of CBO's estimate is in the
example's reference output, read from cbo.gov when the dataset was built
(`build_dataset/sync_dataset.py`).

For now it is the only evaluator the experiment runs (`run_experiment`).

## What a run gets

- `total_cost_difference`. Its score is the base-10 logarithm of the factor
  between the agent's total and CBO's, the larger over the smaller, so never
  negative (it does not say which is the larger): 0 where they are the same,
  0.3 where one is twice the other, 1 where one is ten times the other
  (`estimate_error`, worked out in code). An amount under half a million dollars counts
  as half a million, and where one is a cost and the other a saving
  the logarithms of the two factors from half a million are added (`signed_log`). Its comment, as markdown, is
  a header with the two totals, in millions of dollars, the two At a Glance tables side by side (`comparison_markdown`), then
  Claude's explanation:
  the two totals and the main reason first, then each cause, with
  the figures on each side.

The judge gives no score of its own, so the numbers are not Claude's: it is given an answer form
(`Explanation`) that holds the explanation alone.

Where a total is missing the feedback has no score, since there is no factor
between an amount and none: CBO estimates the three rows together over
neither period, or the agent gave no amount for one. Its comment says which, and Claude is not called. A
run that failed gets the same: no score, and a comment that says it failed.

## Reading the score

- The total is one number, so differences in two rows can cancel: an agent
  that puts under direct spending what CBO counts as spending subject to
  appropriation loses nothing by it.
- Where CBO estimates spending subject to appropriation over five years
  alone, as for most bills, the whole total is over five years: what the
  bill does to direct spending and revenues in years six to ten is not
  scored.
- The agent's amounts under the other columns are not counted.

## Reading the explanation

- It says how much of the difference comes from each of the three rows.
- Where CBO's total and the agent's are both zero, the run still gets its
  feedback: a score of 0 and a short explanation.

- Claude is sent the agent's table with its basis (the run's `markdown`),
  the two tables side by side (`comparison_markdown`), the two totals and the page of CBO's
  estimate (the reference output's `page`). It sees none of the pages the
  agent fetched.
- It is told to use only those, and to say a difference is unexplained when
  they do not account for it. Nothing checks that it did.
- A page that is only a summary of an estimate published as a PDF gives it
  little of CBO's reasoning.

## Files

| File | What it holds |
|---|---|
| `explain_estimate_difference.py` | The evaluator |
| `comparison_markdown.py` | The two At a Glance tables side by side, as markdown |
| `comparison.md.jinja` | The template it fills |
| `estimate_error.py` | The score |
| `dollars_text.py` | An amount as a comment's header gives it |
| `signed_log.py` | An amount on the score's scale of factors of ten |
| `explanation.py` | Claude's answer form |
| `instructions.md` | Its system prompt |
| `prompt.md` | The message: the agent's table with its basis, the two tables side by side, the two totals and the page of CBO's estimate |

Its tests are in `tests/evaluate/judges/estimate/`.
