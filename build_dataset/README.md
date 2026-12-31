# build_dataset

The eval's dataset: what finds its cases, reads the Congressional Budget
Office's estimate of each, and publishes them. A case is one bill with the
text CBO scored and the At a Glance box of CBO's cost estimate of it.

No file holds the cases. They are the examples of the LangSmith dataset
`cbo-cost-estimates-v3`, which the experiment (`python -m evaluate`) runs
over.

## Running it

```powershell
# add up to 10 cases from the 119th Congress's newest estimates
# (needs LANGSMITH_API_KEY and ANTHROPIC_API_KEY in .env)
uv run --env-file .env python -m build_dataset.sync_dataset --count 10 --congress 119

# copy the LangSmith dataset to the Hugging Face Hub
# (needs LANGSMITH_API_KEY and a login that may write: `uv run hf auth login`)
uv run --env-file .env python -m build_dataset.hugging_face.publish_dataset --repo <user>/cbo-cost-estimates
```

A run only adds: an example the dataset holds is never changed. Each case is
written as it is found, so a run that stops on an error keeps what it added.

## How a case is found

`sync_dataset` goes down CBO's list of a Congress's estimates, newest first,
until it has added `--count` cases. An estimate becomes a case if it passes
every step:

1. **`read_feed`** reads CBO's list: one request to cbo.gov.
2. **`is_candidate`** keeps an estimate of one bill that is not a case yet.
3. **`bill_status_of`** reads govinfo.gov's record of the bill: its steps in
   Congress and the printings of its text. One request.
4. **`bill_url_of`** finds the text CBO scored: the printing from the stage
   the estimate's description names ("As ordered reported by the House
   Committee on ... on July 15, 2026"), dated on or after that day. Where a
   committee reported the bill unchanged and that printing is not published,
   it is the text the committee took up. A bill a committee changed is
   passed over until its report is printed, and a later run tries it again.
5. **`read_cbo`** reads CBO's estimate: one Claude call, with the API's web
   fetch (cbo.gov refuses a script from this machine). The estimate's text
   is the fetch's own; the At a Glance box is Claude's copy of it.
6. **`total_cost`** (in the repo's `common/at_a_glance/`) works out the figure the
   agent is scored against: direct spending less revenues, plus spending
   subject to appropriation, all three from one column: ten years where CBO
   estimates all three rows over ten, otherwise five. Most estimates come
   to zero and end here.
7. **`authorization_source_of`** says whether the spending subject to
   appropriation, where it is not zero, is a specified authorization: mostly
   the outlays from amounts the bill, or the law whose authorization it
   extends, names in dollars. One Claude call, sent CBO's estimate. The case
   is added either way.
8. **`bill_text_of`** reads the bill's text from govinfo.gov, as Markdown.
9. **`lang_smith_example`** makes the LangSmith example: the bill, its version and
   its text as inputs; CBO's estimate and that figure as outputs;
   whether the spending subject to appropriation is a specified
   authorization in its metadata (`specified_authorization`).

The experiment runs over the cases not marked a specified authorization.
Predicting one is adding up the amounts the law names, so a case marked as
one is left out unless it is named (`--case`).

CBO's At a Glance table is kept in an `AtAGlanceTable` (in the repo's
`common/at_a_glance/`), the model the agent's own table is in: the headings of its
three columns and three of its rows. The row of the deficit is not kept.

Each estimate added or passed over is listed as the run goes, with why.

## Limits

- The box's figures are copied by a model, not by hand, and a model says
  which figures are specified authorizations, from CBO's estimate alone.
- The examples added before the agent was scored on the total cost were
  chosen by their headline figure (the change in the deficit over ten years
  or, where that was zero, the spending subject to appropriation over
  five). They keep the row of the deficit, that figure (`CBO_estimate`) and
  two figures scored for a time (`CBO_direct_spending` and
  `CBO_spending_subject_to_appropriation`), which nothing reads, and lack
  the column `CBO_total_cost`. Where the deficit was the headline, no model
  was asked whether the spending subject to appropriation is a specified
  authorization. In one, CBO does not estimate direct spending, so it has
  no total cost and its runs get no score.
- The cases are not a sample of all legislation: bills with no budgetary
  effect are left out.
- A bill is a case once: a second estimate of it, at a later stage, is
  skipped.
