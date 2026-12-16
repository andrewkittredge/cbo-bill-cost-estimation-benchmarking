# CBO Bill Cost Estimate Replication

The Congressional Budget Office (CBO) [estimates the fiscal impact](https://www.cbo.gov/cost-estimates) of congressional bills.  This project replicates that CBO's process with LLM agents to judge and compares the generated results with the CBO's.

## Agent
The agent is composed of four sub-agents, replicating the the [CBO's process](https://www.cbo.gov/publication/53519).

1. **Reader**: reads the bill's text and lists its provisions.
2. **Researcher**: searches the web for the facts needed to cost them.
3. **Analyst**: works out the dollar effect of each provision.
4. **Writer**: adds the effects up into the table.

An evaluation runs the agent on bills CBO has already scored, with the pages
that publish CBO's estimates blocked, and sets each predicted table beside
CBO's own, with an explanation of why the deficits differ.

## Avoiding Leakage

CBO's estimates of these bills are on the web, and the agent researches on the
web, so it could look the answer up instead of working it out. To prevent that,
the agent reads web pages only through
[`leak_resistant_web_fetch`](leak_resistant_web_fetch/README.md), a fetch tool
that checks each page before the agent sees it:

1. **Blocked sites**: it refuses any URL on cbo.gov or among the committee
   reports on congress.gov, which reprint CBO's estimates, and any redirect to one.
2. **Leak judge**: Claude Haiku reads every other page, and the tool withholds
   those that report CBO's estimate of the bill, such as a news article that quotes it.

Each run records the pages it asked for as `fetched`, `blocked` or `withheld`.

Two gaps remain. The researcher's web search does not go through this tool: the
same sites are blocked there, but no judge reads the results. And the judge is a
model, so it can miss a page that leaks.

The cases are estimates published since July 2026, after the agent's model was
trained, so that it has not seen them in training.

## Judges

The evaluation uses two LLM judges:

1. **[Difference judge](evaluate/judges/README.md)**: explains why the agent's
   figure differs from CBO's, after each run. It compares the change in the deficit
   over ten years or, where CBO's is zero, the spending subject to appropriation
   over five. It gives no score: the score is worked out in code, as the base-10
   logarithm of the factor between the two figures (0 where they are the same,
   0.3 where one is twice the other, 1 where one is ten times the other).

## Results

The agent usually gets the direction of a bill's effect right, but not its size.
In the latest complete experiment (December 16, 2026: ten bills, one run each,
on Claude Opus 5.5), its figure had the same sign as CBO's for all ten, and was
typically off by a factor of about four (the median).

| How close to CBO's figure | Bills |
|---|---:|
| Within a factor of 2 | 2 of 10 |
| Within a factor of 3 | 4 of 10 |
| Within a factor of 10 | 7 of 10 |

Each bill, closest first, in millions of dollars. A negative amount reduces the deficit.

| Bill | Figure compared | CBO | Agent | Off by a factor of | Score |
|---|---|---:|---:|---:|---:|
| [H.R. 2102](https://www.cbo.gov/publication/62877), Major Richard Star Act | Deficit, 10 years | 12,750 | 8,503 | 1.5 | 0.18 |
| [H.R. 6322](https://www.cbo.gov/publication/62629), Stop Stealing our Chips Act | Deficit, 10 years | 144 | 83 | 1.7 | 0.24 |
| [S. 3041](https://www.cbo.gov/publication/62906), Tribal Warrant Fairness Act | Appropriations, 5 years | 17 | 7 | 2.4 | 0.38 |
| [S. 410](https://www.cbo.gov/publication/62582), Love Lives On Act | Deficit, 10 years | 2,022 | 5,847 | 2.9 | 0.46 |
| [H.R. 8844](https://www.cbo.gov/publication/62634), CBP officer retirement | Deficit, 10 years | 23 | 73 | 3.2 | 0.50 |
| [H.R. 7882](https://www.cbo.gov/publication/62816), Carlsbad mineral leasing | Deficit, 10 years | -110 | -22 | 4.9 | 0.69 |
| [S. 2220](https://www.cbo.gov/publication/62780), Nevada test range veterans | Deficit, 10 years | 230 | 1,180 | 5.1 | 0.71 |
| [H.R. 8183](https://www.cbo.gov/publication/62902), workforce data grants | Appropriations, 5 years | 136 | 10.5 | 13 | 1.11 |
| [H.R. 3872](https://www.cbo.gov/publication/62747), hardrock minerals leasing | Deficit, 10 years | -125 | -4 | 31 | 1.49 |
| [H.R. 2978](https://www.cbo.gov/publication/62536), GUARD Act | Appropriations, 5 years | 128 | 0.9 | 141 | 2.15 |

The mean score is 0.79, a factor of about six; the three largest misses pull it above
the median.

### Where it goes wrong

These causes come from the difference judge's explanations:

- **Grant programs counted as free.** The largest misses are bills that change an
  existing grant program. CBO counts the grants as new spending; the agent reads the
  bill as moving money already provided, and counts almost nothing. H.R. 2978 and
  H.R. 8183 missed this way. So did a bill outside the ten,
  [H.R. 7086](https://www.cbo.gov/publication/62912) on charter school facilities:
  CBO's figure is $1,101 million, and the agent's was under $1 million in both of its trial runs.
- **Number of people affected.** For benefits, the agent gets the mechanism but
  not the count. For S. 410 it assumed 14,000 remarried spouses would reapply for
  benefits; CBO assumed 4,750.
- **Mineral receipts.** The agent builds up from a few likely projects, where CBO
  scales from what the government already collects or was paid for nearby leases.
  Both leasing bills came out far too low.
- **A different version of the bill.** Where the text CBO scored is not on
  govinfo.gov, the agent is given another version. For four of the ten that was the
  bill as introduced. Most of the miss on S. 2220 is provisions that CBO's estimate does not include.

### How far to trust these numbers

- **The sample is small and not random.** It is the first ten of the dataset's 109
  cases, in the order LangSmith lists them. Seven of the ten are compared on the
  deficit, against 37 of the 109.
- **Runs vary.** Five separate runs of H.R. 3872, some on slightly different versions
  of the code, gave between -$2 million and -$7 million, and two of H.R. 2102 gave
  $6,763 million and $8,503 million. That is less than most of the gaps to CBO, so the misses are
  not only noise.
- **One case is older than the cutoff.** CBO published its estimate of H.R. 2978
  in June 2026, before the July start of the other cases.
- **Only one figure per bill is scored.** The rest of the table can be wrong without
  changing the score: for H.R. 2102 the agent put five-year spending subject to
  appropriation at $8 million, and CBO at $3,100 million.

## Sources

- [CBO's cost estimates](https://www.cbo.gov/cost-estimates): the estimates
  the agent's tables are compared with. Each case's page is the `cbo_url` of its example
  in the dataset.
- [CBO's feed of the 119th Congress's cost estimates](https://www.cbo.gov/rss/119congress-cost-estimates.xml):
  the list new cases are found in.
- [Congressional bills on govinfo.gov](https://www.govinfo.gov/app/collection/bills):
  the text of each bill (its `bill_url`).



## Running it

Dependencies are managed with [uv](https://docs.astral.sh/uv/). The eval needs
`ANTHROPIC_API_KEY` and `LANGSMITH_API_KEY` in a `.env` file.

```powershell
uv sync                                         # install dependencies
uv run --env-file .env python -m evaluate      # run the evaluation
```

Each run's feedback `estimate_difference` in LangSmith has the two tables side by side, then the explanation, as its comment.

See [CLAUDE.md](CLAUDE.md) for how the code is laid out.
