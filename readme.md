# CBO Bill Cost Estimate Benchmarking

The Congressional Budget Office (CBO) [estimates the fiscal impact](https://www.cbo.gov/cost-estimates) of congressional bills.  

The CBO cost estimates are an interesting dataset with which to evaulate the research abilities of LLMs.

This project replicates that CBO's process with LLM agents and judges the quality of the agent's responses vs. the CBO's.

## Agent
The agent is composed of four sub-agents, replicating the the [CBO's process](https://www.cbo.gov/publication/53519).

1. **Reader**: reads the bill's text and lists its provisions.
2. **Researcher**: gathers the facts needed to cost them, handing each web
   search to a sub-agent of its own, the searcher, which hands each page it
   finds to one of its own, the page reader.
3. **Analyst**: works out the dollar effect of each provision.
4. **Writer**: adds the effects up into the table.

## Dataset

Each case is a bill, its text and CBO's estimate of it.  The estimates come from [CBO's cost estimates](https://www.cbo.gov/cost-estimates) and [CBO's feed of the 119th Congress's cost estimates](https://www.cbo.gov/rss/119congress-cost-estimates.xml).

- [Hugging Face](https://huggingface.co/datasets/andrewkittredge/cbo-cost-estimates):
  a public copy of the cases.
- [LangSmith](https://aws.smith.langchain.com/public/52093363-55ee-43f5-86b9-12bcd71b3603/d):
  the cases, with every experiment run on them.

## Avoiding Leakage

CBO's estimates of these bills are on the web, and the agent researches on the
web, so it could look the answer up instead of working it out. To prevent that,
the agent reads web pages only through a fetch tool
([`web_fetch`](web_fetch/README.md)) that the eval wraps in two checks
([`leak_detection`](leak_detection/README.md)), which
each page passes before the agent sees it:

1. **Blocked sites**: any URL on cbo.gov or among the committee
   reports on congress.gov, which reprint CBO's estimates, is refused, and any redirect to one.
2. **Leak judge**: Claude Haiku reads every other page, and those that report
   CBO's estimate of the bill, such as a news article that quotes it, are withheld.

Each run records the pages it asked for as `fetched`, `blocked` or `withheld`.

Two gaps remain. The searcher's web search does not go through these checks: the
same sites are blocked there, but no judge reads the results. And the judge is a
model, so it can miss a page that leaks.

## Judges

The evaluation uses two LLM judges:

1. **[Difference judge](evaluate/judges/estimate/README.md)**: explains why the agent's
   total cost of the bill differs from CBO's, after each run. The total cost is
   direct spending less revenues, plus spending subject to appropriation, all
   three over ten years where CBO estimates all three over ten, otherwise over five. It gives no
   score: the score is worked out in code, as the base-10
   logarithm of the factor between the two totals (0 where they are the same,
   0.3 where one is twice the other, 1 where one is ten times the other).

## Results

On Claude Haiku 5.5, over 108 bills, the agent's figure is typically off from CBO's by a factor of
about three, and it has the same direction as CBO's for 96 of them.

[results.md](results.md) has the full results: how close the agent came, where it goes wrong and
how far to trust the numbers.

## Similar projects

No other public project was found that predicts CBO's cost estimates.
[similar_projects.md](similar_projects.md) lists the nearest ones and how each differs.

## Running it

Dependencies are managed with [uv](https://docs.astral.sh/uv/). The eval needs
`ANTHROPIC_API_KEY` and `LANGSMITH_API_KEY` in a `.env` file.

```powershell
uv sync                                         # install dependencies
uv run --env-file .env python -m evaluate      # run the evaluation
.\quick_eval.ps1                                # run it over six large, short bills only
.\quick_eval.ps1 --no-trace                     # the same, sending LangSmith no step of the agent's: less to upload
```

Each run's feedback `total_cost_difference` in LangSmith scores the bill's total cost (direct spending less revenues, plus spending subject to appropriation, all over the longest period CBO estimates all three over) and has the two tables side by side, then the explanation, as its comment.

See [CLAUDE.md](CLAUDE.md) for how the code is laid out.
