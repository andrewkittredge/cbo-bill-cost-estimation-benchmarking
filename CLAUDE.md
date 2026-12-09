# CLAUDE.md

## What this repo is

A deep agent that prepares a cost estimate of a bill in the form the
Congressional Budget Office uses, and an evaluation that sets each estimate
beside CBO's own. The agent and the eval began as copies of the ones in the
formula-harness project, which builds a formula tree for any question; here
the formula tree is gone and the agent's answer is a CBO-form estimate.

- `agent/`: a top-level package, the deep agent
  (`create_deep_agent`, from `deepagents`), laid out as a LangSmith Managed
  Deep Agents project, though it runs in the caller's own process and is not
  deployed there. It has its own `pyproject.toml`, which lists the
  libraries it imports: it is a member of the repo's uv workspace (one
  `uv.lock`, one environment), and the root project depends on it. It is not built
  or installed: the code is imported from the repo root. `agent.py` exports `build_deep_agent`, which builds it, and
  `instructions.md` is its system prompt. The agent does none of the work
  itself: through its `task` tool it has the modeler subagent (named `outlines_estimate`) outline the
  estimate (an `Outline`: the bill, its version, a summary, the first fiscal
  year, the assumptions, the answers to At a Glance's five yes-or-no
  questions, and the `Component`s, each one effect on the budget in one of
  three categories: `direct_spending`, `revenues` or
  `spending_subject_to_appropriation`), then hands each component to a
  researcher subagent (named `estimates_component`), all at the same time, and answers with a short
  reply (`models/reply.py`). A researcher answers with a `LineItem` that
  names its component: a `YearFigure` (budget authority and amount, the
  amount being outlays or, for a revenue component, revenues, in millions of
  dollars) for each of ten fiscal years, the basis of the estimate in prose,
  and the `EstimateInput`s it rests on (name, value, unit, source). There
  are no formulas: the arithmetic is Claude's, and nothing in the code
  checks that the amounts follow from the inputs. Each subagent is a folder under `subagents/` with its
  own `instructions.md`. Subagents cannot hand work on. The
  only file tool is `read_file`, over files kept in the run's state, never
  on disk.

  `prepare_estimate` runs the agent once (`invoke`, so nothing is streamed
  and no step is logged: a run's searches and fetches are in its LangSmith
  trace) and returns a `Prepared`: the reply and the `CostEstimate` (the
  last outline built and, for each of its components, the line item that
  names it). `subagent_answers` reads what a subagent answered its `task`
  calls with from the run's messages, so the agent does not retype them.
  `CostEstimate` (`models/cost_estimate.py`) is a pydantic model, and its
  At a Glance figures are a computed field, `at_a_glance` (a `Glance` of
  four `Windows`): each category added up from the line items over the
  first year, the first five and the first ten; the deficit is direct
  spending less revenues; the ten-year amount of spending subject to
  appropriation is None, "not estimated". Written out (`model_dump`), an
  estimate has those figures too, and they are worked out again when it is
  read back. Nothing in `agent/` lays the estimate out as a page: the eval does (`estimate_markdown`).

  Also here: the model (`chat_model`), its sign-in (`credentials/`: `client`), the web tools (`search_tools`),
  `ResumePausedTurn` and `LLMError`, and `fetch/` (the fetch tool the CBO eval
  gives the subagents in place of the API's, its page judge, the judge's
  `Leak`, and `Page`, a web page a subagent asked it for: `FetchPage` keeps
  the list of them as `pages`).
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
  searches included, until the file is deleted. `ResumePausedTurn` sends back a reply the
  API paused while a server-side search was running, which the agent would
  otherwise take for a malformed answer. The model is LangChain's
  `ChatAnthropic` (`chat_model`, on the SDK client from `credentials/`),
  which records every API request under the call's LangSmith trace as an LLM
  run with the model that answered and its token counts, when
  `LANGSMITH_TRACING` and `LANGSMITH_API_KEY` are set; with them unset
  nothing is traced.

- `evals/cbo/`: an evaluation of the whole pipeline against the Congressional
  Budget Office's cost estimates, run as a LangSmith experiment
  (`python -m evals.cbo`). `dataset/cases.json` holds the cases: for each, a
  request for a cost estimate of a bill in the version CBO scored, and the
  page of CBO's estimate (`cbo_url`). Each also has CBO's headline figure
  (`cbo_millions`, `period`), which the eval does not use: the evaluators
  read CBO's figures from the estimate itself.
  `sync_dataset` makes the LangSmith dataset `cbo-estimate-replication` match the
  file (not `formula-harness-cbo`, which is formula-harness's). `run_model`, the target, is one run of the agent (`prepare_estimate`),
  with the pages that publish CBO's estimates blocked for
  every subagent (`run_model/blocked.py`). The subagents fetch with the
  eval's own `web_fetch` tool (`fetch_tool`, in `agent/fetch/`), which makes the
  request from this machine (`requests`), turns the page or PDF into
  Markdown (`markitdown`), refuses the blocked sites (`may_fetch`) and
  withholds any other page that Claude Haiku finds to report CBO's estimate
  of the bill (`page_leak`, one call per page fetched): an article that
  quotes it, say. A page refused either way is listed in the run's `pages`,
  with the kind `blocked` or `withheld`, beside the ones read (`fetched`). Search is still the API's, so a search result's excerpt is
  not checked, and search results are not in `pages`. Its output (`Answer`) is the estimate as markdown, laid out as CBO
  lays out a cost estimate, for reading in LangSmith (`estimate_markdown`,
  which fills the Jinja template `estimate.md.jinja` beside it: At a Glance,
  the summary, the basis, Table 1 by fiscal year, then each component's
  basis and inputs), the reply, the estimate (with its
  `at_a_glance`) and the pages the subagents asked to fetch.
  `judge_method`, an evaluator,
  marks how the figures were reached: Claude fetches CBO's estimate from
  the example's `cbo_url` (its one tool is a web fetch allowed on cbo.gov
  only; the block list is the agent's, not the judge's), reads the
  agent's estimate (as JSON) beside it and answers with a `Verdict`: the score `method_match`
  from 1 (a different method) to 5 (CBO's method) with a comment on where the
  two part. When it could not read the estimate there is no mark, and the
  comment says why. `compare_models`, the second evaluator,
  sets CBO's figures beside the agent's: Claude fetches the
  estimate the same way and answers with a `Comparison`: CBO's At a Glance
  rows (a `GlanceRow` each; an asterisk is 0, "not estimated" is null) and
  one `Line` per component of CBO's estimate, with CBO's total, the fiscal
  years it covers and the name of the agent's component that stands for the
  same effect, if any. The score `lines_matched` is the share of CBO's
  components the agent's estimate has, and its comment is the comparison as
  markdown (`comparison_markdown`, which fills the Jinja template
  `comparison.md.jinja` beside it): At a Glance with CBO's amount beside the
  agent's, then one row per component, the agent's amounts taken from the
  estimate (`component_total`), not from Claude. `amount_text` prints an
  amount under half a million dollars as `*`, as CBO does. `glance_errors` adds one score
  per row of At a Glance (`error_direct_spending`, `error_revenues`,
  `error_deficit`, `error_spending_subject_to_appropriation`): the agent's
  amount less CBO's, in millions of dollars, over the longest period both
  give. When Claude could not read the estimate there are
  no scores, and the comment says why. The eval's files are in four
  folders: `markdown/` (what the two templates share: `template`, which loads one,
  and its filters `amount_text` and `cell`), `dataset/` (the cases, the example each becomes, with its
  `Reference`, the page of CBO's estimate, and `sync_dataset`), `run_model/` (the target, its `Answer`,
  the blocked pages and `Failed`, what an evaluator gets as
  the outputs of a run that failed) and `judges/`, with one folder per evaluator, named after it
  (`judges/judge_method/`, `judges/compare_models/`). LangSmith passes an evaluator dicts; pydantic's `validate_call`
  on each one builds its `Answer` (or `Failed`) and `Reference` from them. Only what starts the experiment (`main`,
  `run_experiment`, `log_progress`) is at the top. The eval's tests are in `tests/evals/cbo/`, laid out the same way.

- `tests/`: pytest unit tests, in folders named after the packages
  they cover (`agent/` and `evals/cbo/`), one file per function
  tested. Nothing in them leaves the machine: `FakeChatModel` stands in for
  the chat model, and the `no_response_cache` fixture (`conftest.py`) turns
  off the response cache `agent/agent.py` sets. The helpers they share sit
  at the top of `tests/`: `sample_estimate` (a small estimate with one
  component in each category), `sample_answer` and `sample_comparison`.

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
# researcher per component). --case <id> runs one case, --repetitions <n> repeats each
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
