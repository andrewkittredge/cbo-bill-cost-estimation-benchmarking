---
license: cc0-1.0
language:
- en
pretty_name: CBO Cost Estimates
task_categories:
- text-generation
tags:
- congress
- legislation
- budget
- cbo
- forecasting
- government
size_categories:
- n<1K
---

# CBO Cost Estimates

Can a model estimate what a bill would cost the federal budget, the way the
Congressional Budget Office does? Each row is one bill of the 119th Congress:
the bill, the version CBO scored, its text, and the "At a Glance" table of the
cost estimate CBO published of it.

The code that builds the dataset, with an agent that makes the prediction and
an evaluation that scores it, is on GitHub:
[andrewkittredge/cbo-budge-estimation-replication](https://github.com/andrewkittredge/cbo-budge-estimation-replication).

## The task

Given `bill`, `bill_version` and `bill_text`, predict the effects of the bill, in
millions of dollars, on:

- direct spending (outlays),
- revenues,
- spending subject to appropriation (outlays),

each over three periods: the first fiscal year, the first five and the first
ten. The model may research public data, but must not read CBO's estimate of
the bill or anything that reports it: block cbo.gov, and pages that quote the
estimate.

A simple score is the base-10 logarithm of the factor between the predicted
total cost and CBO's (the larger over the smaller). The total cost is direct
spending less revenues, plus spending subject to appropriation, all three
over one period: the third where CBO estimates all three rows over it,
otherwise the second (CBO seldom estimates spending subject to
appropriation over the third). 0.3 is a factor of two, 1 a factor of ten.

## Columns

| Column | What it holds |
|---|---|
| `id` | A short name for the case. |
| `cbo_estimate_published` | The day CBO published its estimate. |
| `bill` | The bill's number and title. |
| `bill_version` | The version of the bill CBO scored, as CBO describes it. |
| `bill_url` | Where govinfo.gov publishes the text CBO scored: the printing from the stage `bill_version` names or, where a committee reported the bill without changing it and that printing is not published, the text the committee took up, which is the same. |
| `bill_text` | The text at `bill_url`, as Markdown. |
| `cbo_estimate_url` | The page of CBO's estimate. |
| `cbo_at_a_glance` | The At a Glance box of CBO's estimate. `periods` has the headings of its three columns, as printed, for example `2027`, `2027-2031`, `2027-2036`. `direct_spending`, `revenues` and `spending_subject_to_appropriation` are three of its rows (the row of the deficit is left out): each has `first`, `five` and `ten`, the amount in each column, in millions of dollars. |
| `cbo_estimate_text` | CBO's estimate as its page gives it (the At a Glance box and the text), as Markdown, for explaining a difference. Never show it to the model being tested. |

In the three rows an asterisk in CBO's box (under $500,000 either way) is 0,
and "not estimated" is null.

## How the cases were chosen

From CBO's list of its cost estimates for the 119th Congress, newest first,
an estimate became a case if it is of one bill, has the text CBO scored of its
bill on govinfo.gov, and the total cost in its At a Glance box is not zero.
Most estimates are passed over because the bill has no budgetary effect. The
earliest cases were chosen by the change in the deficit or, where that was
zero, the spending subject to appropriation. Which text CBO scored is worked out from govinfo.gov's record of the
bill: the steps it took in Congress and the printings of its text.

## How the columns were made

`bill_text` was downloaded from `bill_url` and converted to Markdown.
`cbo_estimate_text` is the estimate in the text of the page at `cbo_estimate_url`. The figures of the At a
Glance box (`cbo_at_a_glance`) were copied from that page by a language model (Claude), not by
hand: check a figure against `cbo_estimate_url` before relying on it.

## Limits

- The dataset is small, and its bills are not a sample of all legislation:
  bills with no budgetary effect are left out.
- CBO's estimate is itself a forecast, not what the bill turned out to cost.
- A bill a committee changed is left out until the committee's report is
  printed, which may be months later or never: the text CBO scored of it is
  published nowhere else. The dataset has fewer such bills than Congress
  considers.

## License

CC0. Bills and CBO's cost estimates are works of the United States
government.
