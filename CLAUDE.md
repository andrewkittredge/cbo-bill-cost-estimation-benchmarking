# CLAUDE.md

## What this repo is

The deep agent and the CBO evaluation from the formula-harness project,
copied from its `cache-requests` branch. The agent turns a question ("how
much will a new deck cost?") into a simple formula
(`deck_cost = permit + materials + labor`) and fills each variable with a
real-world value and its source; the eval runs it against the Congressional
Budget Office's cost estimates.

formula-harness's `server` package is not in this repo. `evals/cbo`,
`tests/conftest.py` and `tests/agent/test_resume_paused_turn.py` still import
it (`model_question`, `evaluate_tree`, `run_agent`, the store), so they do
not run here until it is copied or those imports are replaced.

- `agent/`: a top-level package, the deep agent
  (`create_deep_agent`, from `deepagents`), laid out as a LangSmith Managed
  Deep Agents project, though it runs in the caller's own process and is not
  deployed there. It has its own `pyproject.toml`, which lists the
  libraries it imports: it is a member of the repo's uv workspace (one
  `uv.lock`, one environment), and the root project depends on it. It is not built
  or installed: the code is imported from the repo root. `agent.py` exports `build_deep_agent`, which builds it, and
  `instructions.md` is its system prompt. It imports nothing from `server`:
  the model (`chat_model`), its sign-in (`credentials/`: `client`), the web tools (`search_tools`),
  `ResumePausedTurn` and `LLMError` live here, as does `fetch/` (the fetch tool the CBO eval
  gives the subagents in place of the API's, its page judge, the judge's
  `Leak`, and `Page`, a web page a run retrieved), the answer forms (`Proposal`,
  `Record`, `Reply`) in `models/`. The agent does none of the work
  itself: through its `task` tool it has the modeler subagent (named `builds_model`) build the
  model for the question, then hands each of the model's variables to a
  researcher subagent (named `researches_value`), all at the same time, and answers with a short
  reply (`models/reply.py`). Each subagent is a folder under `subagents/` with its
  own `instructions.md`: `modeler/` answers with a `Proposal`, and
  `researcher/` with a record that names its variable (`TermRecord`, a
  `Record` with the variable's name, whose parts are each a `Part`); a value computed from several figures comes
  back as an expression and its parts. Subagents cannot hand work on. The
  only file tool is `read_file`, over files kept in the run's state, never
  on disk.

  The deep agent and its subagents use the API's prompt caching
  (`AnthropicPromptCachingMiddleware`, which `deepagents` adds, as do the CBO
  eval's two judges, which `plain_agent`, beside `build_deep_agent` in `agent/agent.py`,
  builds), so a request reads what the one before it sent (tools, system
  prompt, earlier turns) at a fraction of the input price.
  Apart from that, `agent/agent.py`, when imported, makes the file
  `formula-harness-responses.db` in the machine's temporary folder LangChain's
  global cache (`set_llm_cache`, a `SQLiteCache`): every reply of every chat
  model in the process is kept in it, and a request the same as an earlier
  one is answered from the file and not sent: the same reply every time,
  searches included, until the file is deleted. `run_agent` (in `server`)
  reads steps and pages from the stream only, and such a reply is not
  streamed, so it gives neither. `ResumePausedTurn` sends back a reply the
  API paused while a server-side search was running, which the agent would
  otherwise take for a malformed answer. The model is LangChain's
  `ChatAnthropic` (`chat_model`, on the SDK client from `credentials/`),
  which records every API request under the call's LangSmith trace as an LLM
  run with the model that answered and its token counts, when
  `LANGSMITH_TRACING` and `LANGSMITH_API_KEY` are set; with them unset
  nothing is traced.

- `evals/cbo/`: an evaluation of the whole pipeline against the Congressional
  Budget Office's cost estimates, run as a LangSmith experiment
  (`python -m evals.cbo`). `dataset/cases.json` holds the estimates: for each, a
  question about what a bill costs, which asks for the answer in millions of dollars, and CBO's headline figure in millions of dollars (`cbo_millions`).
  `sync_dataset` makes the LangSmith dataset `formula-harness-cbo` match the
  file. `run_model`, the target, is one run of the agent (`model_question`),
  then `evaluate_tree`, with the pages that publish the answer blocked for
  every subagent (`run_model/blocked.py`). The subagents fetch with the
  app's own `web_fetch` tool (`fetch_tool`, in `agent/fetch/`), which makes the
  request from this machine (`requests`), turns the page or PDF into
  Markdown (`markitdown`), refuses the blocked sites (`may_fetch`) and
  withholds any other page that Claude Haiku finds to report CBO's estimate
  of the bill (`page_leak`, one call per page fetched): an article that
  quotes it, say. A page refused either way is listed in the run's `pages`,
  with the kind `blocked` or `withheld`. Search is still the API's, so a search result's excerpt is
  not checked. Its output lists every page the run
  retrieved (`pages`) and the model's value in millions of dollars (`millions`, which `in_millions` works out
  from the scale the unit's text names, so it is in CBO's unit whatever unit the model chose). `score_model`
  compares that with CBO's:
  the two figures and their difference (`prediction_model`,
  `prediction_cbo`, `error_absolute`, `error_relative`: scores, so each is
  a column of the experiment). A run that ended without a number gets no
  scores. `judge_method`, a second evaluator,
  marks how the figure was reached: Claude fetches CBO's estimate from
  the example's `cbo_url` (its one tool is a web fetch allowed on cbo.gov
  only; the block list is the model builder's, not the judge's), reads the
  model beside it and answers with a `Verdict`: the score `method_match`
  from 1 (a different method) to 5 (CBO's method) with a comment on where the
  two part. When it could not read the estimate there is no mark, and the
  comment says why. `compare_models`, a third evaluator,
  sets CBO's model beside the agent's line by line: Claude fetches the
  estimate the same way and writes it as a model of the same kind (its
  `Comparison`: CBO's formulas, and one `Line` per quantity with CBO's figure
  and the name of the agent's variable that stands for the same thing, if
  any). The score `lines_matched` is the share of CBO's quantities the
  agent's model has, and its comment is the comparison as markdown
  (`comparison_markdown`, whose table `tabulate` writes): both models'
  formulas, then one row per quantity, the agent's values taken from the
  model, not from Claude. When Claude could not read the estimate there is
  no score, and the comment says why. The eval's files are in five
  folders: `dataset/` (the cases, the example each becomes, with its
  `Reference`, CBO's figure and its estimate's page, and `sync_dataset`), `run_model/` (the target, its `Answer`,
  `in_millions`, the blocked pages and `Failed`, what an evaluator gets as
  the outputs of a run that failed) and one per evaluator, named after it
  (`score_model/`, `judge_method/`, `compare_models/`). LangSmith passes an evaluator dicts; pydantic's `validate_call`
  on each one builds its `Answer` (or `Failed`) and `Reference` from them. Only what starts the experiment (`main`,
  `run_experiment`, `log_progress`) is at the top. The eval's tests are in `tests/evals/cbo/`, laid out the same way.

- `tests/`: pytest unit tests, in folders named after the packages
  they cover (`agent/` and `evals/cbo/`), one file per function
  tested. Nothing in them leaves the machine: `FakeChatModel` stands in for
  the chat model, and the `no_response_cache` fixture (`conftest.py`) turns
  off the response cache `agent/agent.py` sets. The helpers they share sit
  at the top of `tests/`.

## Commands

```powershell
# install / sync dependencies (pyproject.toml + uv.lock)
uv sync

# add a dependency (one that agent/ imports goes in agent/pyproject.toml)
uv add <package>
uv add --package formula-harness-agent <package>

# run the unit tests (no AWS or Anthropic credentials needed)
uv run pytest

# run the CBO eval as a LangSmith experiment (needs LANGSMITH_API_KEY and
# ANTHROPIC_API_KEY in .env; every case is one run of the agent: a modeler, then a
# researcher per variable). --case <id> runs one case, --repetitions <n> repeats each
# (a repetition is the first run's replies again, from the response cache)
uv run --env-file .env python -m evals.cbo

# lint (requires docstrings on public classes and functions)
uv run ruff check

# type-check agent/ and evals/ (pyright strict mode: any violation fails).
# After editing Python, fix every error it reports before finishing
uv run pyright
```

Dependencies are managed with uv. Don't `pip install` into the system Python:
the Anthropic SDK does not install into the Microsoft Store Python because of
the Windows long-path limit.

## Credentials

`client()` in `agent/credentials/client.py` signs in with workload
identity federation when `ANTHROPIC_FEDERATION_RULE_ID` is set: the process
asks STS for a short-lived token naming its IAM role, and the SDK exchanges
it with Anthropic. That is how the deployed formula-harness app signs in.
Locally there is no role to vouch for the process, so local runs use
`ANTHROPIC_API_KEY` from `.env` (which may have spaces around `=`: uv accepts
that).

## Conventions

Implement the minimum that satisfies the request (YAGNI): no extra flags,
fallbacks, configurability or "while I'm here" extras; remove features that
turn out unused.

Before implementing a feature, search for an existing third-party library
that does it: one that is well maintained and popular. Use it instead of
writing the code by hand, and say which libraries were considered.

Avoid closures. A callable that needs configuration is a module-level
function with explicit parameters bound via `functools.partial`, or a small
`@dataclass` with `__call__`.

Prefer `@dataclass` over `TypedDict`/dicts for structured data.

Prefer one function or class per file, named after it.

Prefer `match` statements to `if` statements.

Keep each prompt (a system prompt, or the template of a message sent to
Claude) in its own `.md` file beside the code that reads it, not in a Python
string.

In a notebook, all imports go in the first code cell.

Write a long string as one triple-quoted multi-line string, not as adjacent
string literals wrapped in parentheses. End a line with `\` where the string
should not break.

Python docstrings use Google style: a one-line summary, then `Args:`,
`Returns:` and `Raises:` sections as they apply. A function whose callers are
expected to handle an exception lists it under `Raises:`, with when it
happens.

One expression per line: don't nest a call inside another call's arguments.
Assign the inner result to a named variable on its own line first, so
`proposal = llm.propose(question)` then `names = formula.variables(proposal.expression)`,
not `formula.variables(llm.propose(question).expression)`.
