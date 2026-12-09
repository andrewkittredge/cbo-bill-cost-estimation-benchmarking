# agent

The deep agent. Given a bill ("Prepare a cost estimate of H.R. 3168, as
ordered reported by ..."), one run prepares a cost estimate of it in the form
the Congressional Budget Office uses: At a Glance, a summary of the bill, the
basis of the estimate, and a table of budgetary effects by fiscal year.

It is built with [`deepagents`](https://docs.langchain.com/oss/python/deepagents/overview)
(`create_deep_agent`) and runs inside the caller's own process. Nothing here
is deployed separately.

## How a run goes

```
request
   │
   ▼
agent ──task──▶ modeler ──────────▶ the outline (an Outline): bill, version,
   │                                summary, assumptions, components
   │
   ├──task──▶ researcher (component 1) ─▶ line item
   ├──task──▶ researcher (component 2) ─▶ line item     all at the same time
   ├──task──▶ researcher (component n) ─▶ line item
   │
   ▼
reply
```

1. The agent calls the **modeler** once, with the request word for word. The
   modeler reads the bill and answers with the outline: what the bill does,
   the assumptions, the answers to At a Glance's yes-or-no questions, and the
   components, the effects on the budget that each get their own rows in the
   table.
2. The agent calls a **researcher** for each component, all in one reply, so
   they run in parallel. Each answers with a line item: budget authority and
   outlays (or revenues) for each of ten fiscal years, the basis of the
   estimate, and the inputs it rests on.
3. The agent answers with a short reply for the person.

The agent does no searching or arithmetic itself. It has no web tools: only
the `task` tool, which hands work to a subagent.

## Files

| File | What it holds |
|---|---|
| `prepare_estimate.py` | `prepare_estimate(question)`, which runs the agent and puts the estimate together; `prepared.py` is what it returns |
| `agent.py` | `build_deep_agent(blocked_domains)`, which builds the deep agent, and `plain_agent`, an agent with no subagents |
| `instructions.md` | The agent's system prompt: the three steps above |
| `subagents/modeler/` | The modeler subagent and its system prompt |
| `subagents/researcher/` | The researcher subagent and its system prompt |
| `models/outline.py` | `Outline`, the form of the modeler's answer, with its `Component`s (`component.py`) |
| `models/line_item.py` | `LineItem`, the form of the researcher's answer: a `YearFigure` per fiscal year and its `EstimateInput`s |
| `models/cost_estimate.py` | `CostEstimate`: an outline and its line items |
| `models/reply.py` | `Reply`, the form of the agent's final answer |
| `estimate/at_a_glance.py` | `at_a_glance(estimate)`, which adds the line items up into the `Glance` |
| `estimate/estimate_markdown.py` | `estimate_markdown(estimate, glance)`, the estimate laid out as CBO's are; the other files in `estimate/` write its parts |
| `subagent_answers.py` | `subagent_answers`, which reads a subagent's answers from the run's messages |
| `chat_model.py` | `chat_model()`, the Claude model (`model.py` names it) |
| `credentials/client.py` | `client()`, the signed-in SDK client, with `federated_credentials.py` and `aws_identity_token.py` beside it, and `shared_client_chat_anthropic.py`, which puts the model on it |
| `search_tools.py` | The web search and fetch tools, which run on Anthropic's servers |
| `fetch/` | A fetch tool the caller runs itself, which the CBO eval uses to keep CBO's own estimate from the subagents; its `FetchPage` keeps the list of pages asked for |
| `resume_paused_turn.py` | `ResumePausedTurn`, which sends back a reply the API paused; `check_stop.py` reads why a reply stopped |
| `llm_error.py` | `LLMError`, what a failed run raises |

The answer forms are pydantic models, all in `models/`. Each field's
docstring is its description in the form Claude is given.

Each `instructions.md` is read once, when its module is imported.

## The subagents

**Modeler.** Named `outlines_estimate` in the agent's `task` calls (`NAME` in
`modeler.py`). Answers with an `Outline`. It fetches and reads the bill's
text, decides which provisions change the budget from current law, and
sorts each into direct spending, revenues or spending subject to
appropriation.

**Researcher.** Named `estimates_component` in the agent's `task` calls
(`NAME` in `researcher.py`). Answers with a `LineItem` that names its
component. It works out the figures year by year, in millions of dollars,
and lists the inputs behind them with their sources. The arithmetic is
Claude's own: nothing in the code checks that the amounts follow from the
inputs.

Subagents cannot hand work on: neither has the `task` tool. Each starts with
only what the agent wrote in its `task` call, so the agent's instructions
spell out exactly what to pass.

## How the results are read

The agent's own answer is only the reply. The outline and the line items are
not retyped by it: a subagent with an answer form answers its `task` call
with that answer as JSON, and `subagent_answers` reads those answers from the
run's messages. A line item is matched to its component by the `name` the
researcher echoes back; one that names no component of the outline is left
out.

```python
prepared = prepare_estimate("Prepare a cost estimate of H.R. 3168, ...")
glance = at_a_glance(prepared.estimate)
print(estimate_markdown(prepared.estimate, glance))
```

At a Glance is added up in code from the line items: each part of the
budget over the first year, the first five and the first ten, with the
deficit as direct spending less revenues. The ten-year amount of spending
subject to appropriation is "not estimated", and an amount under half a
million dollars prints as an asterisk, as in CBO's estimates.

## Limits and safety

- **Requests.** The agent may make 6 API requests, and each subagent 8 per
  run (`ModelCallLimitMiddleware`). A reply the API paused during a
  server-side search is resumed without counting (`ResumePausedTurn`).
- **Searches.** One modeler request may search 4 times, one researcher
  request 6 times, and either may fetch 4 pages.
- **Blocked sites.** `blocked_domains` is passed to both subagents' web
  tools. The CBO eval blocks the pages that publish CBO's estimates.
- **Files.** A deep agent comes with file tools. Here the only one left on
  is `read_file`, which it cannot go without, over files kept in the run's
  state. Nothing touches the disk and there is no shell.
- **General-purpose subagent.** `deepagents` adds one by default. It is
  switched off in `agent.py`, so work can only go to the modeler or a
  researcher.
- **Failures.** If any subagent's run fails, the whole run fails: with an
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
LangSmith trace named `prepare_estimate`, with the modeler and every
researcher nested under it.
