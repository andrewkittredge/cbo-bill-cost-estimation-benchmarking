# agent

The app's deep agent. Given a question ("how much does it cost to own a 2024
Camry per year?"), one run builds a model for it (a formula and its
variables) and finds a real-world value for every variable.

It is built with [`deepagents`](https://docs.langchain.com/oss/python/deepagents/overview)
(`create_deep_agent`) and runs inside the app's own process. Nothing here is
deployed separately.

## How a run goes

```
question
   │
   ▼
agent ──task──▶ modeler ──────────▶ the model (a Proposal):
   │                                formula, variables, rationale
   │
   ├──task──▶ researcher (variable 1) ─▶ record
   ├──task──▶ researcher (variable 2) ─▶ record     all at the same time
   ├──task──▶ researcher (variable n) ─▶ record
   │
   ▼
reply
```

1. The agent calls the **modeler** once, with the question word for word.
   The modeler decides whether a formula can answer it. If one can, it
   answers with the formula, its variables and why it has that form.
2. If there is a formula, the agent calls a **researcher** for each
   variable, all in one reply, so they run in parallel. Each searches the
   web and answers with a record: the value, its unit, source, note and
   confidence.
3. The agent answers with a short reply for the person.

The agent does no searching or arithmetic itself. It has no web tools: only
the `task` tool, which hands work to a subagent.

## Files

| File | What it holds |
|---|---|
| `agent.py` | `build_deep_agent(blocked_domains)`, which builds the deep agent |
| `instructions.md` | The agent's system prompt: the three steps above |
| `models/reply.py` | `Reply`, the form of the agent's final answer |
| `models/record.py` | `Record`, the form of a research record |
| `models/part.py` | `Part`, one named figure of a computed value |
| `models/term_record.py` | `TermRecord`, a `Record` with the variable's `name` |
| `subagents/modeler/modeler.py` | The modeler subagent |
| `subagents/modeler/instructions.md` | Its system prompt |
| `subagents/researcher/researcher.py` | The researcher subagent |
| `subagents/researcher/instructions.md` | Its system prompt |
| `models/proposal.py` | `Proposal`, the form of the modeler's answer, made of `variable.py`, `context_question.py` and `rationale_source.py` beside it |
| `chat_model.py` | `chat_model()`, the Claude model (`model.py` names it), on the app's own sign-in |
| `credentials/client.py` | `client()`, the signed-in SDK client, with `federated_credentials.py` and `aws_identity_token.py` beside it, and `shared_client_chat_anthropic.py`, which puts the model on it |
| `search_tools.py` | The web search and fetch tools, which run on Anthropic's servers |
| `resume_paused_turn.py` | `ResumePausedTurn`, which sends back a reply the API paused; `check_stop.py` reads why a reply stopped |
| `llm_error.py` | `LLMError`, what a failed run raises |

The answer forms are pydantic models, all in `models/`.

Each `instructions.md` is read once, when its module is imported. The
modeler's has one placeholder, `{categories}`, which `modeler.py` fills with
the subject areas in `agent/models/proposal.py`.

## The subagents

**Modeler.** Named `builds_model` in the agent's `task` calls (`NAME` in `modeler.py`). Answers with a `Proposal` (`agent/models/proposal.py`): the
question's type (`formula` or `other`), the formula's name, expression and
unit, its variables, a rationale with sources, and tailoring questions. It
may search and fetch, to read a page the question names and to find sources
for the rationale.

**Researcher.** Named `researches_value` in the agent's `task` calls (`NAME` in `researcher.py`). Answers with a `TermRecord`. When a value is computed from
several figures, the record holds an expression over named parts instead of
one number, and each part carries its own value and source. The researcher
finds those parts itself, in the same run.

Subagents cannot hand work on: neither has the `task` tool. Each starts with
only what the agent wrote in its `task` call, so the agent's instructions
spell out exactly what to pass.

## How the results are read

The agent's own answer is only the reply. The model and the records are not
retyped by it: a subagent with an answer form answers its `task` call with
that answer as JSON, and `server/llm/task_answers.py` reads those answers
from the run's messages. A record is matched to its variable by the `name`
the researcher echoes back.

`server/llm/model_question.py` runs the agent and puts the pieces together:

```python
events = model_question("How much will a new deck cost?")
# Step, Step, ... then Modeled({"reply", "proposal", "records", "pages"})
```

`server/model/apply_modeled.py` turns that into a saved model, and
`server/routes/checked_modeled.py` rejects one whose formulas can't be
evaluated.

## Limits and safety

- **Requests.** The agent may make 6 API requests, and each subagent 8 per
  run (`ModelCallLimitMiddleware`). A reply the API paused during a
  server-side search is resumed without counting (`ResumePausedTurn`).
- **Searches.** One modeler request may search 4 times, one researcher
  request 6 times, and either may fetch 4 pages.
- **Blocked sites.** `blocked_domains` is passed to both subagents' web
  tools. The app passes none. The CBO eval blocks the pages that publish its
  answers.
- **Files.** A deep agent comes with file tools. Here the only one left on
  is `read_file`, which it cannot go without, over files kept in the run's
  state. Nothing touches the disk and there is no shell.
- **General-purpose subagent.** `deepagents` adds one by default. It is
  switched off in `agent.py`, so work can only go to the modeler or a
  researcher.
- **Failures.** If any subagent's run fails (Claude declines, an answer is
  cut off, the request limit is reached), the whole run fails with an
  `LLMError`.

## What uses it

- The CBO eval (`evals/cbo/run_model/run_model.py`): one run per case.
- The MCP tool `build_model`: a new model with every variable researched.

The page does not use the agent yet. It calls `propose` and `research`
(`server/llm/`), which are single agents on the same two prompts: `propose`
on the modeler's instructions, `research` on the researcher's. A change to
either `instructions.md` under `subagents/` therefore changes the page too.

## What it depends on

Nothing in `server`: the package imports only itself and its libraries.
`server/llm/` imports from it, never the other way.

Its libraries are listed in `pyproject.toml` here, not in the repo's. The
folder is a member of the repo's uv workspace, so `uv sync` at the repo root
installs them into the one environment, and `uv.lock` there pins them. To add
one: `uv add --package formula-harness-agent <package>`.

## Seeing a run

With `LANGSMITH_TRACING` and `LANGSMITH_API_KEY` set, each run is one
LangSmith trace named `model_question`, with the modeler and every
researcher nested under it.
