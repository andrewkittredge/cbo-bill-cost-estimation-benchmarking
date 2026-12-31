# agent

The agent. Given a bill, its version and its text, one run predicts the At a
Glance table of the cost estimate CBO would publish for it: direct spending,
revenues and spending subject to appropriation, each over the first fiscal
year, the first five and the first ten, in millions of dollars. The table's
row for the deficit is left out.

It is a [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview)
graph of four subagents, each a deep agent built with
[`deepagents`](https://docs.langchain.com/oss/python/deepagents/overview),
and runs in the caller's own process.

## How a run goes

The graph has four nodes in a row, one for each step of CBO's
[How CBO Prepares Cost Estimates](https://www.cbo.gov/publication/53519)
(2018), and no model over them: the order is fixed in code. A node runs its
step's subagent once and keeps the subagent's answer in the graph's state
(`EstimateState`), which carries it to the steps after. A subagent sees only
the one message its node sends it (the bill and its version, then, as
JSON, the answers of the earlier steps it needs) and its files, of which
`/bill.md` is the bill's text, as the caller gave it.

1. **Understand the legislative language.** The **reader**
   reads the bill's text, all of `/bill.md`, and
   answers with a `Legislation`: the bill, its version, the first fiscal
   year and its provisions, each with what it changes from current law and
   the row of the table it would change, if any.
2. **Research potential effects.** The **researcher**
   is sent the legislation and answers with a `Research`: figures and facts,
   each with the provision it bears on and the page it was read on, and what
   it could not find.
3. **Analyze and quantify effects.** The **analyst**
   is sent the legislation and the research and answers with an `Effects`:
   for each provision that changes a row, the amounts over the three periods
   and how they were worked out.
4. **Communicate results.** The **writer** is sent
   the legislation and the effects, adds the effects up and answers with a
   `Prediction`: the bill, its version, the table (an `AtAGlanceTable`, of
   the repo's `common/at_a_glance/`: the headings of its three columns and three
   rows) and the basis of the figures.

The writer's prediction is the run's answer.

The researcher and the analyst read the parts of `/bill.md` that a
provision's account leaves unclear. The reader's only
way to the web is the fetch tool the caller passes in (`fetch_page`, of the
repo's `web_fetch/`). The researcher
has it too, and hands its web searches to a subagent of its own, the
**searcher**, with its `task` tool: the searcher has the
`web_search` tool the caller passes in (the API's web search), and answers
each question in the researcher's form, a `Research`. It hands each page it
wants read to a subagent of its own, the **page reader**, which fetches the
page, reads all of it and answers with the passages that bear on the
question, a `PageAnswer`. The analyst and the writer have no way to the web.
No other subagent can hand work on.

The caller may pass middleware for the three subagents that fetch (the
reader, the researcher and the page reader), to be run around each of their
tool calls, and a context for the run, which LangGraph hands that middleware
with each call. The CBO eval passes two, which keep CBO's own estimate from
the agent (`leak_detection/`). Nothing in `agent/` imports either
package.

An answer reaches a later step as the JSON of what its subagent answered,
written out in code, so nothing can change on the way. The subagents'
arithmetic is not checked.

## Using it

```python
from langchain.agents.middleware import ToolErrorMiddleware

from agent.predict_cost_estimate import predict_cost_estimate
from web_fetch.fetch_failure import fetch_failure
from web_fetch.fetch_page import fetch_page

tell_failures = ToolErrorMiddleware(fetch_failure, tools=[fetch_page])
bill = "H.R. 3168, National Earthquake Hazards Reduction Program Reauthorization Act of 2026"
version = "As ordered reported by the House Committee on ... on July 21, 2026"
search = {"type": "web_search_20260318", "name": "web_search"}
bill_text = "A BILL To ..."
glance = predict_cost_estimate(
    bill, version, bill_text, "claude-opus-5-5", "claude-haiku-5-5", fetch_page, search, [tell_failures], None
)
print(glance.markdown())
```

The last two arguments are the middleware of the subagents that fetch and
the run's context, of which there is none here. The one middleware answers a
fetch that failed with why: `fetch_page` raises, and without it a dead link
ends the run. To keep CBO's own estimate of the bill from the agent, pass the
two of `leak_detection/` before it and a `LeakGuard`, as its README shows.

The CBO eval (`evaluate/run_model/run_model.py`) is its one caller.

## Files

| File | What it holds |
|---|---|
| `predict_cost_estimate.py` | `predict_cost_estimate(bill, version, bill_text, model_name, searcher_model_name, fetch_tool, search_tool, fetch_middleware, context)`, the way in: one run of the graph, returning the writer's `Prediction` |
| `build_graph.py` | `build_graph(model_name, searcher_model_name, fetch_tool, search_tool, fetch_middleware)`, which builds the graph: the four subagents, and which answers each is sent |
| `subagents/` | A folder for each step's subagent (`step_1_reader/`, `step_2_researcher/`, `step_3_analyst/`, `step_4_writer/`), with its system prompt and the form it answers in (`Legislation`, `Effects`, `Prediction`, each with its parts; the researcher's is in `models/`, and the prediction's table in the repo's `common/at_a_glance/`), `searcher/`, the researcher's own subagent, and `page_reader/`, the searcher's, with its form (`PageAnswer`); `RunSubAgent`, the graph's node, which runs one; `prompt.md.jinja`, the message a subagent is sent; and a README on how they were built |
| `models/` | The graph's state (`EstimateState`) and `Research` with its `Finding`, the form the researcher and the searcher both answer in |

## Worth knowing

- **Model.** The subagents all use the Claude model the caller names
  (`model_name`): `chat_model(model_name)`, from the repo's `llm/` package,
  which also signs in. The searcher and the page reader use the one named by
  `searcher_model_name`, which may be the same or a cheaper one: they make
  most of a run's requests. The page reader is given pages of up to some
  600,000 tokens, so that model needs a context window of a million.
- **Response cache.** Importing `build_graph.py` makes
  `formula-harness-responses.db`, in the machine's temporary folder,
  LangChain's global cache (`response_cache`, from the repo's `llm/cache/`):
  a request the same as an earlier one is answered from the file and not
  sent. Delete the file for fresh answers.
- **No limits.** Nothing limits a subagent's API requests or the pages it
  fetches: its run is bounded only by LangGraph's limit on steps.
- **Failures.** If a subagent fails, the run fails, and the steps after it
  are not run. A request Claude declines raises LangChain's
  `ModelRefusalError`, and an answer that does not fit its form (one cut
  off, say) its `StructuredOutputValidationError`; otherwise the error is
  the API's.
- **Traces.** With `LANGSMITH_TRACING` and `LANGSMITH_API_KEY` set, a run is
  one LangSmith trace named `predict_cost_estimate`, with a run for each
  node (`reader`, `researcher`, `analyst`, `writer`) and its subagent's run
  under it, a `searcher` run under the researcher's for each search it
  handed on, and a `page_reader` run under the searcher's for each page. Nothing is streamed or logged step by step, so the trace is
  where a run's fetches are.
- **Dependencies.** Listed in `pyproject.toml` here (the project
  `formula-harness-agent`), a member of the repo's uv workspace. To add one:
  `uv add --package formula-harness-agent <package>`.
