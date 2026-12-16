# Results

On Claude Haiku 5.5, the agent's figure is typically off from CBO's by a factor of about
three (the median is 3.3). For a quarter of the bills it is off by more than ten, or in the
wrong direction. These results are from one experiment,
[`main-claude-haiku-5-5-1fa2ff70`](https://aws.smith.langchain.com/o/0fffeb72-5c2a-4db4-863b-512db204221d/datasets/18b6b5bd-9d0c-491a-89f5-2ce71ea2c912/compare?selectedSessions=1b2ad493-b8dc-4686-adbf-610a3272ba8f)
(the link needs access to the LangSmith workspace), run on December 16, 2026 over all 109 cases, once each.
The difference judge ran on Claude Opus 5.5, which is also the agent's default model. The agent
finished 108 of the 109.

The readme says [how the agent works](readme.md#agent) and [what the judge and the score are](readme.md#judges).

| | All bills | Compared on the deficit, 10 years | Compared on appropriations, 5 years |
|---|---:|---:|---:|
| Bills | 108 | 36 | 72 |
| Same direction as CBO | 96 | 26 | 70 |
| Within a factor of 2 | 35 | 8 | 27 |
| Within a factor of 3 | 52 | 16 | 36 |
| Within a factor of 10 | 80 | 25 | 55 |
| Median factor | 3.3 | 3.7 | 3.0 |
| Mean score | 0.87 | 1.26 | 0.67 |

The deficit is the harder figure. The agent got the direction right for 10 of the 11 bills that
CBO says reduce it, but for only 16 of the 25 that CBO says increase it: it counted nothing
for five of those and a saving for four. Answering "increase" every time would have been right
for 25 of the 36, about as often as the agent was.

The agent's figures are too large for small bills and too small for large ones:

| Size of CBO's figure | Bills | Median factor | Agent's figure larger | Agent's figure smaller |
|---|---:|---:|---:|---:|
| Under $10 million | 43 | 4.4 | 37 | 5 |
| $10 million to $100 million | 39 | 2.2 | 21 | 18 |
| $100 million or more | 26 | 4.1 | 7 | 19 |

For one of the smallest bills, the two figures are the same.

## Where it goes wrong

These causes come from the difference judge's explanations, mostly of the larger misses:

- **Small jobs costed as large ones.** For a report, a task force or a rule, CBO often
  assumes an employee or two, or work added to what an agency already does. The agent
  assumes a new team. For H.R. 2152, whose main cost is a yearly report, it assumed about ten new
  staff: $14 million against CBO's $1 million.
- **Existing programs counted as already paid for.** When a bill renews or changes a grant
  program, CBO counts the full amount authorized. The agent often counts only the change from
  current funding, or nothing. H.R. 5160 (stem cell programs) came out at $8 million
  against $233 million, and H.R. 7086 (charter school facilities) at $54 million against $1,101 million.
- **Arithmetic slips.** In three bills the total cannot come from the amounts the agent gives for it. For S. 791
  it describes an authorization of $750,000 a year, then reports $2,800 million over
  five years. H.R. 3276 and S. 2102 have errors of the same kind. Nothing in the code checks
  the arithmetic.
- **Spending put in the wrong row.** CBO counts part of the cost of some veterans' health care bills
  as paid from a mandatory fund, which adds to the deficit. The agent put all of S. 1868 under
  appropriations, so its deficit figure is 0 against CBO's $177 million. The two largest misses,
  S. 2378 and S. 4965, also come from fees and premiums that the agent left out or put in the wrong row.
- **Number of people affected.** For H.R. 2102 the agent guessed 5,000 to 7,000 military
  retirees, where CBO counts about 58,000: $950 million against $12,750 million.
- **A different version of the bill.** Where the text CBO scored is not on govinfo.gov, the
  agent is given another version. For 39 of the 108 that was the bill as introduced, not as the
  committee approved it. That explains some large misses, such as H.R. 5351 ($398 million against
  $2,775 million), but those 39 were no further off than the rest (a median factor of 2.4, against 3.8).

## How far to trust these numbers

- **One run per bill.** The experiment does not show how much the agent's figure would change
  from one run to the next.
- **One bill has no score.** The run for S. 4784, the National Defense Authorization Act,
  failed when the reader's list of provisions was cut off partway. It has the largest CBO figure in the
  dataset ($29,627 million), and it is left out of the counts above.
- **One score is not in LangSmith.** S. 4259 has no feedback from the judge, so its score here was worked
  out afterward with the same code. LangSmith's mean, over the other 107, is 0.86.
- **A close figure can be luck.** For H.R. 8870 the agent was within 3% of CBO, but only because errors
  of about $2 billion each in direct spending and in revenues nearly cancel.
- **The mean is pulled up by wrong directions.** Where one figure is an increase and the other a
  decrease, the score adds up how far each is from zero, so seven bills have scores from 2.3 to 7.5. The median
  describes a typical bill better.
- **Only one figure per bill is scored.** The rest of the table can be wrong without changing the score.
- **One case is older than the rest.** CBO published its estimate of H.R. 2978 in June 2026,
  before the July start of the other cases.
