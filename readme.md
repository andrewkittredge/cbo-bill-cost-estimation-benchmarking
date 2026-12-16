# CBO Bill Cost Estimate Replication

The Congressional Budget Office (CBO) [estimates the fiscal impact](https://www.cbo.gov/cost-estimates) of congressional bills.

This is an agent that attempts to replicate the [CBO's process](https://www.cbo.gov/publication/53519).

The agent is composed of four sub-agents, replicating the CBO's process.

An AI agent that reads a bill before Congress and predicts the "At a Glance"
table of the cost estimate the Congressional Budget Office (CBO) would publish
for it: the bill's effect on direct spending, revenues, spending subject to
appropriation and the deficit, in millions of dollars over the first year, the
first five years and the first ten.

The agent is four Claude subagents run in a fixed order, one for each step of
CBO's own method:

1. **Reader**: reads the bill's text and lists its provisions.
2. **Researcher**: searches the web for the facts needed to cost them.
3. **Analyst**: works out the dollar effect of each provision.
4. **Writer**: adds the effects up into the table.

An evaluation runs the agent on bills CBO has already scored, with the pages
that publish CBO's estimates blocked, and sets each predicted table beside
CBO's own, with an explanation of why the deficits differ.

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
uv run pytest                                   # unit tests (no credentials needed)
uv run --env-file .env python -m evaluate      # run the evaluation
```

Each run's feedback `estimate_difference` in LangSmith has the two tables side by side, then the explanation, as its comment.

See [CLAUDE.md](CLAUDE.md) for how the code is laid out.
