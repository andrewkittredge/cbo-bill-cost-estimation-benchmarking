# CLAUDE.md

## What this repo is

An agent that predicts the At a Glance table of the cost estimate the
Congressional Budget Office would publish for a bill, and an evaluation that
sets each table beside CBO's own. The agent and the eval began as copies of
the ones in the formula-harness project, which builds a formula tree for any
question; here the formula tree is gone and the agent's answer is the table.

- `agent/`: a top-level package, the agent: a LangGraph graph (`StateGraph`)
  of four subagents, each a deep agent (`create_deep_agent`, from
  `deepagents`), one for each step of CBO's "How CBO Prepares Cost
  Estimates" (2018). It runs in the caller's own process. It has its own `pyproject.toml`, which lists the
  libraries it imports: it is a member of the repo's uv workspace (one
  `uv.lock`, one environment), and the root project depends on it. It is not built
  or installed: the code is imported from the repo root. `build_graph.py` has `build_graph`, which builds it.
  No model is over the four: the graph's nodes (`reader`, `researcher`,
  `analyst`, `writer`) run in that order, fixed in code, and its state
  (`EstimateState`, in `models/estimate_state.py`: the request, the bill's
  text and each step's answer, None until it is given) carries the answers
  from one step to the next. A node is a `RunSubAgent`
  (`subagents/run_sub_agent.py`): it runs its step's subagent once, on one
  message (the Jinja template `prompt.md.jinja` beside it: the request,
  then, as JSON in tags named for them, the answers of the steps before it
  that it needs), and keeps the subagent's answer (its run's
  `structured_response`) in the state. The JSON is written from the pydantic
  object the earlier subagent answered with (`model_dump_json`), so no model
  copies an answer from one step to the next.
  The reader (named `understands_legislation`) reads the bill's text (the file `/bill.md`) and
  answers with a `Legislation`: the bill, its version, the first fiscal year
  and its `Provision`s, each with the `Row` of the table it would change, or
  none. The researcher (`researches_effects`), sent the legislation, answers with a `Research`: its
  `Finding`s, each with the page it was read on, and what is missing. The
  analyst (`quantifies_effects`), sent the legislation and the research, answers with an `Effects`: an `Effect` for
  each provision that changes a row, its amounts and how they were worked
  out. The writer (`communicates_results`), sent the legislation and the effects, adds them up and answers with an
  `AtAGlanceTable` (`models/at_a_glance_table.py`):
  the bill, its version, the first fiscal year, three rows (`direct_spending`,
  `revenues`, `spending_subject_to_appropriation`, each a `Windows`: the
  amount in millions of dollars over the first year, the first five and the
  first ten) and the basis of the figures in prose. That table is the run's
  answer. There are no components, figures
  by year or formulas: the arithmetic is Claude's, and nothing in the code
  checks it. Each
  subagent is a folder under `subagents/` (`step_1_reader/`, `step_2_researcher/`,
  `step_3_analyst/`, `step_4_writer/`) with its own `instructions.md`; `subagents/README.md`
  says how they were built. None can hand work
  on: `build_graph.py` turns off the general-purpose subagent a deep agent
  would otherwise have, and with it the `task` tool. No subagent is given middleware here: each has the file
  tools `deepagents` gives by default and no limit on its requests.

  `predict_cost_estimate` is given the request, the bill's text and the id of
  the Claude model its subagents use (`model_name`). It runs
  the graph once (`invoke`, so nothing is streamed
  and no step is logged: a run's fetches are in its LangSmith
  trace) and returns the writer's answer, the `AtAGlanceTable`, as the
  writer gave it. Each node starts its subagent with the bill's text in the
  file `/bill.md` (`BILL_PATH`) and no other file: the reader reads all of
  it with `read_file`, and the researcher and the analyst may.
  The table's fourth row is a computed field of `AtAGlanceTable`, `deficit`: direct
  spending less revenues. Written out (`model_dump`), a table has it too,
  and it is worked out again when the table is read back. The table
  lays itself out as a page of markdown (`AtAGlanceTable.markdown`, which
  fills the Jinja template `at_a_glance_table.md.jinja` beside it: the bill,
  the table, then the basis). `models/markdown/` has what that template and the
  eval's share: `template`, which loads one, its filter `amount_text` and
  `ROWS`, the table's rows and their labels.

  Only `build_graph.py` and `predict_cost_estimate.py` are at the top of `agent/`: the rest
  is in folders.
  The reader's only web tool is the fetch tool the caller passes to
  `predict_cost_estimate`. The researcher has it too, and the API's web
  search (`web_search`, which Anthropic's servers run), whose definition the
  caller also passes (`search_tool`). The analyst and the writer have no way to the web.
  The subagents use the API's prompt caching
  (`AnthropicPromptCachingMiddleware`, which `deepagents` adds), so a request reads what the one before it sent (tools, system
  prompt, earlier turns) at a fraction of the input price.
  Apart from that, `agent/build_graph.py`, when imported, makes the file
  `formula-harness-responses.db` in the machine's temporary folder LangChain's
  global cache (`set_llm_cache`, a `SQLiteCache`): every reply of every chat
  model in the process is kept in it, and a request the same as an earlier
  one is answered from the file and not sent: the same reply every time,
  until the file is deleted. The model is LangChain's
  `ChatAnthropic` (`chat_model`, in `llm/`, given the model's id, on the SDK client from `llm/credentials/`),
  which records every API request under the call's LangSmith trace as an LLM
  run with the model that answered and its token counts, when
  `LANGSMITH_TRACING` and `LANGSMITH_API_KEY` are set; with them unset
  nothing is traced.

- `llm/`: a top-level package, the Claude model and its sign-in, which the
  agent and the eval both use. Like `agent/` it has its own `pyproject.toml`
  (the project `claude-llm`), is a member of the uv workspace, and is
  imported from the repo root, not built or installed. It imports nothing of
  `agent/`. `chat_model` is the chat model of the Claude model it is given, `model.py` names
  the eval's own (`MODEL`: its judge's, the one that reads CBO's estimates and the
  agent's unless `--model` names another; with it `BETAS`, `FALLBACKS`), `LLMError` is what a failed call raises, and
  `credentials/` has the signed-in SDK client (`client`) and
  `SharedClientChatAnthropic`, a `ChatAnthropic` on it.

- `leak_resistant_web_fetch/`: a top-level package, the web fetch tool the eval gives the
  subagent. Like `agent/` it has its own `pyproject.toml` (the project
  `leak-resistant-web-fetch`), is a member of the uv workspace, and is imported from the
  repo root, not built or installed. Nothing in `agent/` imports it, and it
  imports nothing of `agent/`: the chat model of its page judge is passed in
  (`FetchPage`'s `judge`), so the caller chooses the model and its sign-in.
  `FetchPage` fetches a page from this machine, and the caller makes it into
  a tool (`StructuredTool.from_function`, with the `TOOL_NAME`,
  `TOOL_DESCRIPTION` and `TOOL_ARGS` beside it). Also here: `may_fetch`, its
  page judge (`page_leak`), the judge's `Leak`, and `Page`,
  a web page a subagent asked it for: `FetchPage` keeps the list of them as
  `pages`.

- `build_dataset/`: a top-level package, the eval's dataset: its cases, CBO's
  estimates of them, and what builds and publishes it. Like `agent/` it has its own
  `pyproject.toml` (the project `build-dataset`), is a member of the uv workspace, and is
  imported from the repo root, not built or installed. It imports `llm/` and nothing of
  `agent/` or `evaluate/`. `cases/cases.json` holds the cases: for each, a
  request for the At a Glance table of a cost estimate of a bill in the version CBO scored, where
  the bill's text is published on govinfo.gov (`bill_url`: that version, or
  the nearest one published) and the
  page of CBO's estimate (`cbo_url`). Each also has CBO's headline figure
  (`cbo_millions`, `period`: the change in the deficit over ten years or, where that is zero, the
  spending subject to appropriation over five), which the evaluator scores the agent against.
  `sync_dataset` (run on its own: see Commands) makes the LangSmith dataset
  `cbo-estimate-replication` match the file (not `formula-harness-cbo`, which
  is formula-harness's). Each example's inputs are the question, the
  `bill_url` and the bill's text (`bill_text`), which `bill_text_of` reads
  from there with one request from this machine (`requests`, then
  `markitdown`), unless the example already holds it, so a
  bill is fetched once. Each example's reference output (`Reference`) is
  CBO's estimate: its `cbo_url`, the whole `page` as Markdown and its At a
  Glance box, `cbo` (a `CboGlance`: the three column headings as printed and
  four rows, a `GlanceRow` each; an asterisk is 0, "not estimated" is null).
  `read_cbo` reads both with one Claude call through the Anthropic client,
  whose one tool is the API's web fetch allowed on cbo.gov only (cbo.gov
  refuses a download from a script here): the page is the text the fetch
  returned (`page_text`), the box is Claude's copy of it. `reference_of`
  keeps what an example already holds, so an estimate is read once. An example's outputs are an `Expected`
  (`example/expected.py`, which `example_of` makes): the `Reference` and two keys more, `CBO_estimate`,
  the case's `cbo_millions`, and `periods`, the box's three column headings.
  Beside `sync_dataset` it has eight folders: `lang_chain/`, which copies the
  dataset's examples to a second LangSmith dataset, `cbo-cost-estimates`, and shares that one
  (`publish_dataset`, run on its own: see Commands), because a share link of a dataset shows
  its experiments too; `hugging_face/`, which publishes the
  LangSmith dataset as a public one on the Hugging Face Hub (`publish_dataset`, run on its own: see
  Commands): a row for each example (`row_of`), in the split `test`, under the card `README.md`
  beside it; `cases/`, the cases,
  `load_cases` and `save_cases`; `find_cases/`, which adds cases to cases.json from CBO's newest
  estimates (`find_cases`, run on its own: see Commands): it reads CBO's list of the 119th Congress's
  estimates (`read_feed`, one Claude Haiku call with the API's web fetch) and makes a case of each
  estimate, newest first, that is of one bill, was published since July 2026 (after the agent's
  model was trained), has its bill's text on govinfo.gov (`bill_url_of`) and a headline figure
  that is not zero in its At a Glance box (`headline_of`, from `read_cbo`); `bill_text/`, `bill_text_of`; `reference/`, the `Reference` with its `CboGlance`, and `reference_of`;
  `read_cbo/`, which reads the page of CBO's estimate; and `example/`, the example each
  case becomes. Its tests are in `tests/build_dataset/`, laid out the same way.

- `evaluate/`: a top-level package, an evaluation of the whole pipeline against the Congressional
  Budget Office's cost estimates, run as a LangSmith experiment
  (`python -m evaluate`). Like `agent/` it has its own `pyproject.toml` (the project
  `evaluate`), is a member of the uv workspace, and is imported from the repo root, not
  built or installed. It runs over the LangSmith dataset `build_dataset/` builds: an example's inputs are the
  question, the `bill_url` and the bill's text, and its outputs an `Expected` (CBO's estimate, a `Reference`, and
  the headline figure the evaluator scores the agent against, `CBO_estimate`). `run_model`, the target, is one run of the agent (`predict_cost_estimate`)
  on the model the experiment was started with (`--model`, which `run_experiment` binds
  to it with `partial`, names the experiment after and records in its metadata),
  given the example's question and bill text, with the pages that publish CBO's estimates blocked for
  the subagents (`run_model/blocked.py`), in the researcher's web search too (its `blocked_domains`). They fetch with the
  eval's own `leak_resistant_web_fetch` tool (a `FetchPage`, in `leak_resistant_web_fetch/`), which makes the
  request from this machine (`requests`), turns the page or PDF into
  Markdown (`markitdown`), refuses the blocked sites (`may_fetch`) and
  withholds any other page that Claude Haiku (the judge `run_model` makes and passes it) finds to report CBO's estimate
  of the bill (`page_leak`, one call per page fetched): an article that
  quotes it, say. A page refused either way is listed in the run's `pages`,
  with the kind `blocked` or `withheld`, beside the ones read (`fetched`). What the researcher's
  web search returned is not in `pages`, and no judge reads it: only the blocked sites are kept out of it. Its output (`Answer`) is the table as markdown, for reading in
  LangSmith (`AtAGlanceTable.markdown`), the
  `AtAGlanceTable` (with its `deficit`) and the pages the subagents asked
  to fetch.
  There is one evaluator, `explain_estimate_difference`. CBO's estimate is the example's reference
  output, so it fetches nothing. `amount_text` (in `agent/models/markdown/`) prints an
  amount under half a million dollars as `*`, as CBO does. `explain_estimate_difference` has Claude explain why the
  agent's figure differs from CBO's headline figure (the example's `CBO_estimate`; the agent's is its own for
  the same row and column, which `agent_estimate_of` picks as `headline_of` picked CBO's: its `deficit` over
  ten years where CBO's is not zero, otherwise its spending subject to appropriation over five): one call of `MODEL`, whichever model the agent used
  (`chat_model`), made by an openevals judge (`create_llm_as_judge`, with
  `Explanation` as its answer form, so it gives no score), sent the agent's table with its basis (the `Answer`'s
  `markdown`), the two boxes side by side as markdown (`comparison_markdown`, beside it, which fills the Jinja template
  `comparison.md.jinja`, the agent's amounts taken from its `AtAGlanceTable`), the figure to explain (its row, CBO's column and the two amounts) and the page of CBO's estimate
  (the `Reference`'s `page`). Its feedback `estimate_difference` has the base-10 logarithm of the factor between the
  agent's figure and `CBO_estimate` (the larger over the smaller, so never negative: 0.3 where one is twice the other, 1 where
  ten times) as its score (`estimate_error`, worked out in code, not
  by Claude; an amount under half a million dollars counts as half a million, and where one is an increase and
  the other a decrease the logarithms of the two factors from half a million are added: `signed_log`, beside it) and the explanation as its comment, as markdown. Its system prompt
  (`instructions.md`) and its message (`prompt.md`) are beside it. A run that failed gets no feedback from it. The eval's files are in three
  folders: `run_model/` (the target, its `Answer`,
  the blocked pages and `Failed`, what an evaluator gets as
  the outputs of a run that failed) and `judges/`, with a folder for the evaluator, named after it
  (`judges/explain_estimate_difference/`). LangSmith passes an evaluator dicts; pydantic's `validate_call`
  on it builds its `Answer` (or `Failed`) and `Expected` from them. Only what starts the experiment (`main`,
  `run_experiment`, `log_progress`) is at the top. When the experiment ends,
  `run_experiment` writes a page of HTML for each case in the folder `output` of
  the working directory (which git ignores), named after the case, then the
  experiment (`match-act-cbo-claude-opus-5-5-….html`): for each of the case's runs, the
  At a Glance box of CBO's estimate on the left and the agent's table on the
  right, or that the run failed, then the judge's explanation (the comment
  of the feedback `estimate_difference`, its markdown made HTML by
  `markdown-it-py`). `report/` has it: `comparison_of` reads a
  `Comparison` from one of the experiment's results, and `comparison_html`
  fills the Jinja template `comparison.html.jinja` with them (`template`
  escapes what a template named `.html.jinja` is given). The eval's tests are in `tests/evaluate/`, laid out the same way.

- `tests/`: pytest unit tests, in folders named after the packages
  they cover (`agent/`, `leak_resistant_web_fetch/`, `build_dataset/` and `evaluate/`), one file per function
  tested. Nothing in them leaves the machine: `FakeChatModel` stands in for
  the chat model, and the `no_response_cache` fixture (`conftest.py`) turns
  off the response cache `agent/build_graph.py` sets. The helpers they share sit
  at the top of `tests/`: `sample_glance` (a table with a figure in every row), `sample_answer`, `sample_cbo` and `sample_reference`.

## Commands

```powershell
# install / sync dependencies (pyproject.toml + uv.lock)
uv sync

# add a dependency (one that agent/, llm/, leak_resistant_web_fetch/, build_dataset/ or evaluate/ imports
# goes in its own pyproject.toml)
uv add <package>
uv add --package formula-harness-agent <package>
uv add --package claude-llm <package>
uv add --package leak-resistant-web-fetch <package>
uv add --package build-dataset <package>
uv add --package evaluate <package>

# run the unit tests (no AWS or Anthropic credentials needed)
uv run pytest

# run the CBO eval as a LangSmith experiment (needs LANGSMITH_API_KEY and
# ANTHROPIC_API_KEY in .env; every case is one run of the agent: its four
# subagents, then one Claude call that explains how its deficit differs from
# CBO's). --case <id> runs one case, --repetitions <n> repeats each
# (a repetition is the first run's replies again, from the response cache),
# --model <id> has the agent use that Claude model (default: MODEL, in
# llm/model.py); the judge's model stays MODEL
uv run --env-file .env python -m evaluate

# build the eval's LangSmith dataset from cases.json: reads the bill's text
# from govinfo.gov and CBO's estimate
# from cbo.gov (a Claude call) for each new case: the whole page, as Markdown,
# and its At a Glance box. Run it after changing
# cases.json; the experiment no longer syncs the dataset itself
uv run --env-file .env python -m build_dataset.sync_dataset

# add cases to cases.json from CBO's newest cost estimates: one Claude Haiku
# call reads CBO's list of them, then one Claude call reads each estimate
# tried, and most are passed over (no budgetary effect). Sync the dataset after
uv run --env-file .env python -m build_dataset.find_cases.find_cases --count 10

# publish the LangSmith dataset as a public dataset on the Hugging Face Hub
# (needs LANGSMITH_API_KEY in .env and a Hugging Face login that may write:
# `uv run hf auth login`). Run it after syncing the dataset
uv run --env-file .env python -m build_dataset.hugging_face.publish_dataset --repo <user>/cbo-cost-estimates

# publish a copy of the LangSmith dataset that anyone with its link can read:
# the dataset `cbo-cost-estimates`, with the examples and no experiments.
# Prints its address. Run it after syncing the dataset
uv run --env-file .env python -m build_dataset.lang_chain.publish_dataset

# lint (requires docstrings on public classes and functions)
uv run ruff check

# type-check agent/, llm/, leak_resistant_web_fetch/, build_dataset/ and evaluate/ (pyright strict mode: any violation fails).
# After editing Python, fix every error it reports before finishing
uv run pyright
```

Dependencies are managed with uv. Don't `pip install` into the system Python:
the Anthropic SDK does not install into the Microsoft Store Python because of
the Windows long-path limit.

## Credentials

`client()` in `llm/credentials/client.py` signs in with workload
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

Don't write a function that only calls another function and is called from
only one place: make the call at that place instead.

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
