# explain_estimate_difference

The eval's evaluator. It has Claude explain why each of the agent's two
scored figures differs from CBO's: the row "Direct Spending (Outlays)" of At
a Glance over ten years (the table's third column), and the row "Spending
Subject to Appropriation (Outlays)" over five (its second: CBO seldom
estimates that row over ten). Each is read from CBO's table and from the
agent's in the same row and column (`figures_of`). It calls a model: one Claude call per run (`chat_model`, on `MODEL`
whichever model the agent used), made by an openevals judge (`create_llm_as_judge`). It fetches nothing: the page of CBO's estimate is in the
example's reference output, read from cbo.gov when the dataset was built
(`build_dataset/sync_dataset.py`).

For now it is the only evaluator the experiment runs (`run_experiment`).

## What a run gets

- `direct_spending_difference` and
  `spending_subject_to_appropriation_difference`, one for each figure
  (`figure_feedback`). A score is the base-10 logarithm of the factor
  between the agent's amount and CBO's, the larger over the smaller, so never
  negative (it does not say which is the larger): 0 where they are the same,
  0.3 where one is twice the other, 1 where one is ten times the other
  (`estimate_error`, worked out in code). An amount under half a million dollars counts
  as half a million, and where one is an increase and the other a decrease
  the logarithms of the two factors from half a million are added (`signed_log`). A comment, as markdown, is
  a header with the row, the column and the two amounts, in millions of dollars, the two At a Glance tables side by side (`comparison_markdown`), then
  Claude's explanation of that figure:
  the row, the two amounts and the main reason first, then each cause, with
  the figures on each side.

The judge gives no score of its own, so the numbers are not Claude's: it is given an answer form
(`Explanation`) that holds the two explanations alone.

A figure either side did not estimate gets no feedback: there is no factor
between an amount and none. A run that failed gets none at all.

## Reading the explanations

- Each explanation is of its own row. The other rows are left out, unless
  one side put under one of them what the other counted in the row
  explained. Revenues are not scored, and neither is the deficit.
- Where CBO's amount and the agent's are both zero, the figure still gets
  its feedback: a score of 0 and an explanation of one sentence.

- Claude is sent the agent's table with its basis (the run's `markdown`),
  the two tables side by side (`comparison_markdown`), the two figures to explain and the page of CBO's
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
| `figures_of.py` | The two figures, CBO's amount beside the agent's, a `Figure` each |
| `figure.py` | `Figure`: a row and column, with the two amounts |
| `figure_feedback.py` | The feedback for one figure |
| `comparison_markdown.py` | The two At a Glance tables side by side, as markdown |
| `comparison.md.jinja` | The template it fills |
| `estimate_error.py` | The score |
| `dollars_text.py` | An amount as a comment's header gives it |
| `signed_log.py` | An amount on the score's scale of factors of ten |
| `explanation.py` | Claude's answer form |
| `instructions.md` | Its system prompt |
| `prompt.md` | The message: the agent's table with its basis, the two tables side by side, the two figures to explain and the page of CBO's estimate |

Its tests are in `tests/evaluate/judges/`.
