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
2. The agent answers with a short reply for the person.

The agent does no searching or arithmetic itself. It has no web tools: only
the `task` tool, which hands work to the subagent.

## Files

| File | What it holds |
|---|---|
| `estimate/prepare_estimate.py` | `prepare_estimate(question)`, which runs the agent and reads the table; `prepared.py` is what it returns |
| `agent.py` | `build_deep_agent(blocked_domains)`, which builds the deep agent |
| `instructions.md` | The agent's system prompt: the two steps above |
| `subagents/estimator/` | The estimator subagent and its system prompt |
| `models/at_a_glance_table.py` | `AtAGlanceTable`, the form of the estimator's answer: three rows (a `Windows` each, `windows.py`), the basis, and `deficit`, a computed field |
| `models/reply.py` | `Reply`, the form of the agent's final answer |
| `estimate/subagent_answers.py` | `subagent_answers`, which reads a subagent's answers from the run's messages |
| `llm/chat_model.py` | `chat_model()`, the Claude model (`model.py` names it) |
| `credentials/client.py` | `client()`, the signed-in SDK client, with `federated_credentials.py` and `aws_identity_token.py` beside it, and `shared_client_chat_anthropic.py`, which puts the model on it |
| `tools/search_tools.py` | The web search and fetch tools, which run on Anthropic's servers |
| `fetch/` | A fetch tool the caller runs itself, which the CBO eval uses to keep CBO's own estimate from the subagent; its `FetchPage` keeps the list of pages asked for |
| `middleware/resume_paused_turn.py` | `ResumePausedTurn`, which sends back a reply the API paused; `check_stop.py` reads why a reply stopped |
| `llm/llm_error.py` | `LLMError`, what a failed run raises |

The answer forms are pydantic models, all in `models/`. Each field's
docstring is its description in the form Claude is given.

Each `instructions.md` is read once, when its module is imported.

## The subagent

**Estimator.** Named `estimates_bill` in the agent's `task` call (`NAME` in
`estimator.py`). Answers with an `AtAGlanceTable`. It fetches and reads the bill's
text, decides which provisions change the budget from current law, works
the amounts out for ten years and adds them up into the table's three
periods. The arithmetic is Claude's own: nothing in the code checks it.

It cannot hand work on: it has no `task` tool. It starts with only what the
agent wrote in its `task` call, which is the request word for word.

## How the result is read

The agent's own answer is only the reply. The table is not retyped by it:
a subagent with an answer form answers its `task` call with that answer as
JSON, and `subagent_answers` reads it from the run's messages.

```python
prepared = prepare_estimate("Predict the At a Glance table of ... H.R. 3168, ...")
print(prepared.glance.direct_spending.ten)
print(prepared.glance.model_dump_json(indent=2))
```

The estimator gives three rows. The fourth, the increase or decrease in the
deficit, is worked out in code: direct spending less revenues.

## Limits and safety

- **Requests.** The estimator may make 12 API requests
  (`ModelCallLimitMiddleware`). A reply of its that the API paused during a
  server-side search is resumed without counting (`ResumePausedTurn`). The
  agent itself has no middleware of this repo and no limit of its own.
- **Searches.** One estimator request may search 6 times and fetch 4 pages.
- **Blocked sites.** `blocked_domains` is passed to the estimator's web
  tools. The CBO eval blocks the pages that publish CBO's estimates.
- **Files.** A deep agent comes with file tools. The estimator's only one
  is `read_file`, which it cannot go without, over files kept in the run's
  state. The agent itself has the ones `deepagents` gives by default.
- **General-purpose subagent.** `deepagents` adds one by default. It is
  switched off in `agent.py`, so work can only go to the estimator.
- **Failures.** If the estimator's run fails, the whole run fails: with an
  `LLMError` when Claude declines or an answer is cut off, otherwise with
  the error the API or the request limit raised.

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
LangSmith trace named `prepare_estimate`, with the estimator nested under
it.
