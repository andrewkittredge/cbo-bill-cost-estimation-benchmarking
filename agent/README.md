# agent

The deep agent. Given a bill, its version and its text, one run predicts the At a
Glance table of the cost estimate CBO would publish for it: direct spending,
revenues, the deficit and spending subject to appropriation, each over the
first fiscal year, the first five and the first ten, in millions of dollars.

It is built with [`deepagents`](https://docs.langchain.com/oss/python/deepagents/overview)
and runs in the caller's own process.

## How a run goes

1. The agent hands the request, word for word, to the **estimator** subagent
   (`estimates_bill`) through its `task` tool. The agent does no research or
   arithmetic itself.
2. The estimator reads the bill (the file `/bill.md`, which the run starts
   with: the text the caller gave), researches what it changes in the budget
   and answers with an `AtAGlanceTable`: the bill, its version, the first
   fiscal year, three rows and the basis of the figures. Its only way to the
   web is the `web_fetch` tool the caller passes in: it has no search, and
   it cannot hand work on.
3. The agent answers with a `Reply`: a short reply and a copy of the table.

The deficit row is worked out in code (direct spending less revenues).
Nothing else is checked: not the estimator's arithmetic, and not the agent's
copy of the table.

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
| `subagents/estimator/` | The estimator and its system prompt |
| `models/` | The answer forms (`AtAGlanceTable`, `Windows`, `Reply`) and the table's markdown template |

## Worth knowing

- **Model.** Both the agent and the estimator use `chat_model()` from the
  repo's `llm/` package, which also signs in.
- **Response cache.** Importing `build_deep_agent.py` makes
  `formula-harness-responses.db`, in the machine's temporary folder,
  LangChain's global cache: a request the same as an earlier one is answered
  from the file and not sent. Delete the file for fresh answers.
- **No limits.** Nothing limits either one's API requests or the pages the
  estimator fetches: a run is bounded only by LangGraph's limit on steps.
- **Failures.** If the estimator fails, the run fails. An answer that does
  not fit its form raises LangChain's `StructuredOutputValidationError`;
  otherwise the error is the API's.
- **Traces.** With `LANGSMITH_TRACING` and `LANGSMITH_API_KEY` set, a run is
  one LangSmith trace named `predict_cost_estimate`. Nothing is streamed or
  logged step by step, so the trace is where a run's fetches are.
- **Dependencies.** Listed in `pyproject.toml` here (the project
  `formula-harness-agent`), a member of the repo's uv workspace. To add one:
  `uv add --package formula-harness-agent <package>`.
