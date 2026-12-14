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
the bill's text, a request to predict the "At a Glance" table of CBO's cost
estimate of it, and the table CBO published.

Every estimate here was published in July 2026 or later, so that it is newer
than the training data of the models the dataset was first used to test. The
column `published` has the day: check it against the training cutoff of the
model you test, and drop the rows that are older.

## The task

Given `question` and `bill_text`, predict the effects of the bill, in
millions of dollars, on:

- direct spending (outlays),
- revenues,
- the deficit (direct spending less revenues),
- spending subject to appropriation (outlays),

each over three periods: the first fiscal year, the first five and the first
ten. The model may research public data, but must not read CBO's estimate of
the bill or anything that reports it: block cbo.gov, and pages that quote the
estimate.

A simple score is the base-10 logarithm of the factor between a predicted
figure and CBO's (the larger over the smaller): the deficit over the third
period or, where CBO's is zero, the spending subject to appropriation over
the second. 0.3 is a factor of two, 1 a factor of ten.

## Columns

| Column | What it holds |
|---|---|
| `id` | A short name for the case. |
| `bill` | The bill's number and title. |
| `published` | The day CBO published its estimate. |
| `question` | The request: names the bill and the version CBO scored. |
| `bill_url` | Where the bill's text is published on govinfo.gov: the version CBO scored, or the nearest one published. |
| `bill_text` | The text at `bill_url`, as Markdown. |
| `cbo_url` | The page of CBO's estimate. |
| `periods` | The headings of the three columns of the At a Glance box, as printed, for example `2027`, `2027-2031`, `2027-2036`. |
| `direct_spending`, `revenues`, `deficit`, `spending_subject_to_appropriation` | The four rows of the box. Each has `first`, `five` and `ten`: the amount in each column, in millions of dollars. |
| `cbo_page` | CBO's estimate as its page gives it (the At a Glance box and the text), as Markdown, for explaining a difference. Never show it to the model being tested. |

In the four rows an asterisk in CBO's box (under $500,000 either way) is 0,
and "not estimated" is null.

## How the cases were chosen

From CBO's list of its cost estimates for the 119th Congress, newest first,
an estimate became a case if it is of one bill, was published in July 2026 or
later, has its bill's text on govinfo.gov, and has a headline figure in its
At a Glance box that is not zero. Most estimates are passed over because the
bill has no budgetary effect.

## How the columns were made

`bill_text` was downloaded from `bill_url` and converted to Markdown.
`cbo_page` is the estimate in the text of the page at `cbo_url`. The figures of the At a
Glance box were copied from that page by a language model (Claude), not by
hand: check a figure against `cbo_url` before relying on it.

## Limits

- The dataset is small, and its bills are not a sample of all legislation:
  bills with no budgetary effect are left out.
- CBO's estimate is itself a forecast, not what the bill turned out to cost.
- `bill_text` is sometimes a different version of the bill from the one CBO
  scored, where that one is not published.

## License

CC0. Bills and CBO's cost estimates are works of the United States
government.
