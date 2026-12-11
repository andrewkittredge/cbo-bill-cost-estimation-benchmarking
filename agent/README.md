# agent

The deep agent. Given a bill ("Predict the At a Glance table of the
Congressional Budget Office's cost estimate of H.R. 3168, as ordered
reported by ..."), one run predicts the table: direct spending, revenues,
the deficit and spending subject to appropriation, each over the estimate's
first fiscal year, its first five and its first ten, in millions of
dollars. It builds nothing else of a cost estimate: no components and no
figures by year.

It is built with [`deepagents`](https://docs.langchain.com/oss/python/deepagents/overview)
(`create_deep_agent`) and runs inside the caller's own process. Nothing here
is deployed separately.

## How a run goes

```
request
   │
   ▼
agent ──task──▶ estimator ──▶ the table (an AtAGlanceTable): bill, version, first
   │                          year, three rows, the basis of the figures
   ▼
reply
```

1. The agent calls the **estimator** once, with the request word for word.
   The estimator reads the bill, researches what it changes in the budget,
   and answers with the table and one or two paragraphs on what the figures
   rest on.
2. The agent answers with a short reply for the person and a copy of the
   table.

The agent does no searching or arithmetic itself. It has no web tools: the
`task` tool hands work to the subagent. Neither it nor the estimator is
given middleware here: each has only what `deepagents` gives every agent.

## Files

Only the agent itself and `predict_cost_estimate` are at the top of the folder. Everything else is in a
folder named for what it holds.

| File | What it holds |
|---|---|
| `build_deep_agent.py` | `build_deep_agent(fetch_tool)`, which builds the deep agent |
| `instructions.md` | The agent's system prompt: the two steps above |
| `subagents/estimator/` | The estimator subagent (`estimator_sub_agent.py`) and its system prompt (`instructions.md`) |
| `predict_cost_estimate.py` | `predict_cost_estimate(question, fetch_tool)`, the way in: it runs the agent and returns its answer, a `Reply`. The caller makes the tool: the CBO eval's is a `FetchPage`, from the repo's `leak_resistant_web_fetch/` package |
| `models/at_a_glance_table.py` | `AtAGlanceTable`, the form of the estimator's answer: three rows (a `Windows` each, `windows.py`), the basis, and `deficit`, a computed field |
| `models/at_a_glance_table.md.jinja` | The Jinja template `AtAGlanceTable.markdown()` fills: the table as a page of markdown, as CBO lays the box out |
| `models/markdown/` | What that template and the eval's share: `template`, which loads one, its filter `amount_text`, and `ROWS`, the table's rows and their labels |
| `models/reply.py` | `Reply`, the form of the agent's final answer: the reply and the table |
| `llm/chat_model.py` | `chat_model()`, the Claude model (`model.py` beside it names it) |
| `llm/llm_error.py` | `LLMError`, what a failed run raises |
| `credentials/client.py` | `client()`, the signed-in SDK client, with `federated_credentials.py` and `aws_identity_token.py` beside it, and `shared_client_chat_anthropic.py`, which puts the model on it |

The answer forms are pydantic models, all in `models/`. Each field's
docstring is its description in the form Claude is given.

Each `instructions.md` is read once, when its module is imported.

## The subagent

**Estimator.** Named `estimates_bill` in the agent's `task` call (`NAME` in
`estimator_sub_agent.py`). Answers with an `AtAGlanceTable`. Its only way to the web is the `web_fetch` tool it is given: it has no
search, so it works out the address of each page it reads. It fetches and reads the bill's
text, decides which provisions change the budget from current law, works
the amounts out for ten years and adds them up into the table's three
periods. The arithmetic is Claude's own: nothing in the code checks it.

It cannot hand work on: it has no `task` tool. It starts with only what the
agent wrote in its `task` call, which is the request word for word.

## How the result is read

The agent's own answer (the run's `structured_response`, a `Reply`) holds
both the reply and the table. The estimator answers the agent's `task` call
with the table as JSON, and the agent copies it into its answer: nothing in
the code checks the copy against the estimator's.

```python
from langchain_core.tools import StructuredTool

from agent.llm.chat_model import chat_model
from agent.predict_cost_estimate import predict_cost_estimate
from leak_resistant_web_fetch.fetch_page import TOOL_ARGS, TOOL_DESCRIPTION, TOOL_NAME, FetchPage

question = "Predict the At a Glance table of ... H.R. 3168, ..."
# The chat model that says whether a page gives CBO's estimate away.
judge = chat_model()
fetch = FetchPage(question, blocked_domains=["cbo.gov"], judge=judge)
tool = StructuredTool.from_function(
    func=fetch, name=TOOL_NAME, description=TOOL_DESCRIPTION, args_schema=TOOL_ARGS
)
response = predict_cost_estimate(question, tool)
print(response.glance.direct_spending.ten)
print(response.glance.model_dump_json(indent=2))
```

The estimator gives three rows. The fourth, the increase or decrease in the
deficit, is worked out in code: direct spending less revenues.

## Limits and safety

- **Requests.** Neither the agent nor the estimator has a limit on its API
  requests: a run is bounded only by LangGraph's limit on steps.
- **The web.** The estimator has no search, Anthropic's or any other: it
  reads the web only through `web_fetch`, which runs on the caller's
  machine. Nothing limits how many pages it fetches.
- **Blocked sites.** `FetchPage` is made with the sites it refuses. The CBO
  eval blocks the pages that publish CBO's estimates.
- **Files.** The agent and the estimator have the file tools `deepagents`
  gives by default.
- **General-purpose subagent.** `deepagents` adds one by default. It is
  switched off in `build_deep_agent.py`, so work can only go to the estimator.
- **Failures.** If the estimator's run fails, the whole run fails. An
  answer that does not fit its form (Claude declined, the answer was cut
  off) fails with LangChain's
  `StructuredOutputValidationError`, from the estimator or the agent;
  otherwise the error is the API's. `predict_cost_estimate` raises an `LLMError`
  when the agent answers without having the bill estimated.

## What uses it

The CBO eval (`evals/cbo/run_model/run_model.py`): one run per case.

## What it depends on

Only itself and its libraries, which are listed in `pyproject.toml` here,
not in the repo's. The folder is a member of the repo's uv workspace, so
`uv sync` at the repo root installs them into the one environment, and
`uv.lock` there pins them. To add one:
`uv add --package formula-harness-agent <package>`.

## Seeing a run

With `LANGSMITH_TRACING` and `LANGSMITH_API_KEY` set, each run is one
LangSmith trace named `predict_cost_estimate`, with the estimator nested under
it.
