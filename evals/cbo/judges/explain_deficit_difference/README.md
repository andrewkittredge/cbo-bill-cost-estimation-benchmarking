# explain_deficit_difference

One of the eval's three evaluators (the others are `compare_models` and
`at_a_glance_scores`, in the folders beside this one). It has Claude explain
why the agent's change in the deficit differs from CBO's: the row "Increase
or Decrease (-) in the Deficit" of At a Glance, over the longest period CBO
gives, which `at_a_glance_scores` scores as `deficit_error`. It is the only
evaluator that calls a model: one Claude call per run (`chat_model`, the
agent's model), made by an openevals judge (`create_llm_as_judge`). It fetches nothing: the page of CBO's estimate is in the
example's reference output, read from cbo.gov when the dataset was built
(`evals/cbo/dataset/sync_dataset.py`).

For now it is the only evaluator the experiment runs (`run_experiment`).

## What a run gets

- `deficit_difference`: its score is the gap between the agent's deficit and
  CBO's, never negative (so it does not say which is the larger), in
  millions of dollars over the longest period CBO gives (`deficit_error`,
  worked out in code; none where CBO gives no deficit). Its comment is
  Claude's explanation, as markdown:
  the two deficit figures and the main reason first, then each cause, with
  the figures on each side.

The judge gives no score of its own, so the number is not Claude's: it is given an answer form
(`Explanation`) that holds the explanation alone.

A run that failed gets no feedback.

## Reading the explanation

- The deficit row is direct spending less revenues, so the explanation is of
  those two rows. Spending subject to appropriation is left out, unless one
  side put under it what the other counted as direct spending or revenues.

- Claude is sent the agent's table with its basis (the run's `markdown`),
  the two tables side by side (as in `at_a_glance`) and the page of CBO's
  estimate (the reference output's `page`). It sees none of the agent's
  searches or the pages it fetched.
- It is told to use only those, and to say a difference is unexplained when
  they do not account for it. Nothing checks that it did.
- A page that is only a summary of an estimate published as a PDF gives it
  little of CBO's reasoning.

## Files

| File | What it holds |
|---|---|
| `explain_deficit_difference.py` | The evaluator |
| `deficit_error.py` | The score |
| `explanation.py` | Claude's answer form |
| `instructions.md` | Its system prompt |
| `prompt.md` | The message that holds the two estimates |

Its tests are in `tests/evals/cbo/judges/explain_deficit_difference/`.
