# agent

The deep agent. Given a bill, its version and its text, one run predicts the At a
Glance table of the cost estimate CBO would publish for it: direct spending,
revenues, the deficit and spending subject to appropriation, each over the
first fiscal year, the first five and the first ten, in millions of dollars.

It is built with [`deepagents`](https://docs.langchain.com/oss/python/deepagents/overview)
and runs in the caller's own process.

## How a run goes

The agent does no research or arithmetic itself. Through its `task` tool it
calls four subagents in turn, one for each step of CBO's
[How CBO Prepares Cost Estimates](https://www.cbo.gov/publication/53519)
(2018). A subagent sees only what the agent sends it (the request, word for
word, and the answers (JSON) of the earlier steps it needs) and the run's
files, of which `/bill.md` is the bill's text, as the caller gave it.

1. **Understand the legislative language.** The **reader**
   (`understands_legislation`) reads the bill's text, all of `/bill.md`, and
   answers with a `Legislation`: the bill, its version, the first fiscal
   year and its provisions, each with what it changes from current law and
   the row of the table it would change, if any.
2. **Research potential effects.** The **researcher** (`researches_effects`)
   is sent the legislation and answers with a `Research`: figures and facts,
   each with the provision it bears on and the page it was read on, and what
   it could not find.
3. **Analyze and quantify effects.** The **analyst** (`quantifies_effects`)
   is sent the legislation and the research and answers with an `Effects`:
   for each provision that changes a row, the amounts over the three periods
   and how they were worked out.
4. **Communicate results.** The **writer** (`communicates_results`) is sent
   the legislation and the effects, adds the effects up and answers with an
   `AtAGlanceTable`: the bill, its version, the first fiscal year, three
   rows and the basis of the figures.

The agent then answers with a `Reply`: a short reply and a copy of the table.

The researcher and the analyst read the parts of `/bill.md` that a
provision's account leaves unclear. The reader's and the researcher's only
way to the web is the `web_fetch` tool the caller passes in: they have no
search. The analyst and the writer have no way to it. No subagent can hand
work on.

The deficit row is worked out in code (direct spending less revenues).
Nothing else is checked: not the subagents' arithmetic, and not the agent's
copies of their answers.

## Using it

```python
from langchain_core.tools import StructuredTool

from agent.predict_cost_estimate import predict_cost_estimate
from leak_resistant_web_fetch.fetch_page import TOOL_ARGS, TOOL_DESCRIPTION, TOOL_NAME, FetchPage
from llm.chat_model import chat_model

question = "Predict the At a Glance table of ... H.R. 3168, ..."
judge = chat_model()
fetch = FetchPage(question, blocked_domains=["cbo.gov"], judge=judge)
tool = StructuredTool.from_function(
    func=fetch, name=TOOL_NAME, description=TOOL_DESCRIPTION, args_schema=TOOL_ARGS
)
bill_text = "A BILL To ..."
response = predict_cost_estimate(question, bill_text, tool)
print(response.reply)
print(response.glance.markdown())
```

The CBO eval (`evals/cbo/run_model/run_model.py`) is its one caller.

## Files

| File | What it holds |
|---|---|
| `predict_cost_estimate.py` | `predict_cost_estimate(question, bill_text, fetch_tool)`, the way in: one run of the agent, returning its `Reply` |
| `build_deep_agent.py` | `build_deep_agent(fetch_tool)`, which builds the agent |
| `instructions.md` | The agent's system prompt |
| `subagents/` | A folder for each step's subagent (`step_1_reader/`, `step_2_researcher/`, `step_3_analyst/`, `step_4_writer/`), with its system prompt, and a README on how they were built |
| `models/` | The answer forms (`Legislation`, `Research`, `Effects`, `AtAGlanceTable`, `Reply` and their parts) and the table's markdown template |

## Worth knowing

- **Model.** The agent and its subagents all use `chat_model()` from the
  repo's `llm/` package, which also signs in.
- **Response cache.** Importing `build_deep_agent.py` makes
  `formula-harness-responses.db`, in the machine's temporary folder,
  LangChain's global cache: a request the same as an earlier one is answered
  from the file and not sent. Delete the file for fresh answers.
- **No limits.** Nothing limits anyone's API requests or the pages the
  subagents fetch: a run is bounded only by LangGraph's limit on steps.
- **Failures.** If a subagent fails, the run fails. An answer that does
  not fit its form raises LangChain's `StructuredOutputValidationError`;
  otherwise the error is the API's.
- **Traces.** With `LANGSMITH_TRACING` and `LANGSMITH_API_KEY` set, a run is
  one LangSmith trace named `predict_cost_estimate`. Nothing is streamed or
  logged step by step, so the trace is where a run's fetches are.
- **Dependencies.** Listed in `pyproject.toml` here (the project
  `formula-harness-agent`), a member of the repo's uv workspace. To add one:
  `uv add --package formula-harness-agent <package>`.
