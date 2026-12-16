# explain_estimate_difference

The eval's evaluator. It has Claude explain
why the agent's figure differs from CBO's headline figure, the example's
`CBO_estimate`: the row "Increase or Decrease (-) in the Deficit" of At a
Glance over ten years or, where CBO's is zero or not estimated, the row "Spending Subject to
Appropriation (Outlays)" over five. The agent's figure is its own for that
row and column (`agent_estimate_of`). It calls a model: one Claude call per run (`chat_model`, on `MODEL`
whichever model the agent used), made by an openevals judge (`create_llm_as_judge`). It fetches nothing: the page of CBO's estimate is in the
example's reference output, read from cbo.gov when the dataset was built
(`build_dataset/sync_dataset.py`).

For now it is the only evaluator the experiment runs (`run_experiment`).

## What a run gets

- `estimate_difference`: its score is the base-10 logarithm of the factor
  between the agent's figure and `CBO_estimate`, the larger over the smaller, so never
  negative (it does not say which is the larger): 0 where they are the same,
  0.3 where one is twice the other, 1 where one is ten times the other
  (`estimate_error`, worked out in code). An amount under half a million dollars counts
  as half a million, and where one is an increase and the other a decrease
  the logarithms of the two factors from half a million are added (`signed_log`). Its comment, as markdown, is
  a header with the two figures, in millions of dollars, the two At a Glance tables side by side (`comparison_markdown`), then
  Claude's explanation:
  the row, the two figures and the main reason first, then each cause, with
  the figures on each side.

The judge gives no score of its own, so the number is not Claude's: it is given an answer form
(`Explanation`) that holds the explanation alone.

A run that failed gets no feedback.

## Reading the explanation

- Where the figure is the deficit, the explanation is of direct spending and
  revenues, which make it up. Spending subject to appropriation is left out,
  unless one side put under it what the other counted as direct spending or
  revenues. Where the figure is spending subject to appropriation, the other
  rows are left out in the same way.

- Claude is sent the agent's table with its basis (the run's `markdown`),
  the two tables side by side (`comparison_markdown`), the figure to explain and the page of CBO's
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
| `agent_estimate_of.py` | The agent's figure for the row and column of CBO's headline figure, an `AgentEstimate` |
| `agent_estimate.py` | `AgentEstimate`: that figure, with its row and column |
| `comparison_markdown.py` | The two At a Glance tables side by side, as markdown |
| `comparison.md.jinja` | The template it fills |
| `estimate_error.py` | The score |
| `dollars_text.py` | An amount as the comment's header gives it |
| `signed_log.py` | An amount on the score's scale of factors of ten |
| `explanation.py` | Claude's answer form |
| `instructions.md` | Its system prompt |
| `prompt.md` | The message: the agent's table with its basis, the two tables side by side, the figure to explain and the page of CBO's estimate |

Its tests are in `tests/evaluate/judges/`.
