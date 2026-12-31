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
  (`EstimateState`, in `models/estimate_state.py`: the bill, its version, its
  text and each step's answer, None until it is given) carries the answers
  from one step to the next. A node is a `RunSubAgent`
  (`subagents/run_sub_agent.py`): it runs its step's subagent once, on one
  message (the Jinja template `prompt.md.jinja` beside it: the bill and its version,
  then, as JSON in tags named for them, the answers of the steps before it
  that it needs), and keeps the subagent's answer (its run's
  `structured_response`) in the state. The JSON is written from the pydantic
  object the earlier subagent answered with (`model_dump_json`), so no model
  copies an answer from one step to the next.
  The reader reads the bill's text (the file `/bill.md`) and
  answers with a `Legislation`: the bill, its version, the first fiscal year
  and its `Provision`s, each with the `Row` of the table it would change, or
  none. The researcher, sent the legislation, answers with a `Research`: its
  `Finding`s, each with the page it was read on, and what is missing. The
  analyst, sent the legislation and the research, answers with an `Effects`: an `Effect` for
  each provision that changes a row, its amounts and how they were worked
  out. The writer, sent the legislation and the effects, adds them up and answers with a
  `Prediction` (`subagents/step_4_writer/prediction.py`):
  the bill, its version, the table (`table`, an `AtAGlanceTable`, of `common/at_a_glance/`: the headings of its
  three columns, `periods`, and three rows, `direct_spending`,
  `revenues`, `spending_subject_to_appropriation`, each a `Windows`: the
  amount in millions of dollars over the first year, the first five and the
  first ten) and the basis of the figures in prose. That prediction is the run's
  answer. The table has no row for the deficit. There are no components, figures
  by year or formulas: the arithmetic is Claude's, and nothing in the code
  checks it. Each
  subagent is a folder under `subagents/` (`step_1_reader/`, `step_2_researcher/`,
  `step_3_analyst/`, `step_4_writer/`) with its own `instructions.md` and the form it answers in,
  with that form's parts: `Legislation`, `Provision` and `Row` in the reader's, `Effects` and `Effect` in the analyst's,
  `Prediction` in the writer's, `PageAnswer` and `Passage` in the page reader's. The
  analyst's `Effect` takes its `Row` from the reader's folder and its `Windows` from `common/at_a_glance/`.
  `Research` and its `Finding`, which the researcher and the searcher both answer in, are in no
  subagent's folder but in `models/`. `subagents/README.md`
  says how they were built. `build_graph.py` turns off the general-purpose
  subagent a deep agent would otherwise have, so only the researcher can
  hand work on: it hands its web searches to a subagent of its own, the
  searcher (`subagents/searcher/`: `searcher_sub_agent`, a deep agent passed on as a
  `CompiledSubAgent` of `deepagents`, on a model of its own (`searcher_model_name`), with its own
  `instructions.md`), through the `task` tool, one question a call, and is
  sent its answer, a `Research`, as JSON. The searcher fetches no page itself: it hands each to a subagent of its own,
  the page reader (`subagents/page_reader/`: `page_reader_sub_agent`, a declarative `SubAgent`, on the searcher's
  model), one page and one question a call, and is sent its answer, a `PageAnswer`, as JSON: what the page covers,
  the `Passage`s that bear on the question, word for word with their context and the values it took from them (it sees the table, the searcher does not), and links worth following. The page
  reader reads all of the page, which `deepagents` would otherwise put in a file for it to search
  (its `FilesystemMiddleware`, given here, turns that off), and cannot hand work on. A page of more than 150,000 characters it
  reads in parts (`read_in_parts`, the other middleware, beside it, made with LangChain's `@wrap_model_call` decorator): one request a part, side by side, each at most some 88,000 tokens, because Claude
  Haiku's price per token is five times higher for a prompt of more than 100,000; the answers are joined in code, without those of parts Claude declined to read. Each other subagent has the file
  tools `deepagents` gives by default. None has a limit on its requests.

  `predict_cost_estimate` is given the bill (its number and title), its version, its text and the id of
  the Claude model its subagents use (`model_name`) and the id of the one the searcher uses
  (`searcher_model_name`: the same, or a cheaper one), and the two web tools,
  the middleware of the subagents that fetch (`fetch_middleware`) and the run's
  context (`context`), of which below. It runs
  the graph once (`invoke`, with that context, so nothing is streamed
  and no step is logged: a run's fetches are in its LangSmith
  trace) and returns the writer's answer, the `Prediction`, as the
  writer gave it. Each node starts its subagent with the bill's text in the
  file `/bill.md` (`BILL_PATH`) and no other file: the reader reads all of
  it with `read_file`, and the researcher and the analyst may.
  The prediction
  lays itself out as a page of markdown (`Prediction.markdown`, which
  fills the Jinja template `prediction.md.jinja` beside it: the bill,
  the table, then the basis). It loads that template with `load_jinja_template`, of `common/`, as `RunSubAgent`
  loads its message. `models/` has nothing but the
  graph's state and `Research` with its `Finding`.

  Only `build_graph.py` and `predict_cost_estimate.py` are at the top of `agent/`: the rest
  is in folders.
  The reader's only web tool is the fetch tool the caller passes to
  `predict_cost_estimate` (`fetch_page`, of `web_fetch/`). The researcher has it too, and so does the page
  reader. Those three are also given the middleware the caller passes
  (`fetch_middleware`, a list, the first outermost; the page reader's goes after its own), which is run around
  each of their tool calls, and LangGraph hands it the run's context with each call (`request.runtime.context`),
  in a subagent's subagent too: what the caller wants done around a fetch, and what it goes by. The searcher has the API's web search (`web_search`, which Anthropic's
  servers run), whose definition the caller also passes (`search_tool`), and reads pages only through the page reader:
  the researcher does not search itself. The analyst and the writer have no way to the web.
  The subagents use the API's prompt caching
  (`AnthropicPromptCachingMiddleware`, which `deepagents` adds), so a request reads what the one before it sent (tools, system
  prompt, earlier turns) at a fraction of the input price.
  Apart from that, `agent/build_graph.py`, when imported, makes the file
  `formula-harness-responses.db` in the machine's temporary folder LangChain's
  global cache (`set_llm_cache`, given `response_cache`, of `llm/cache/`: a `ReplayableSQLiteCache`, a `SQLiteCache` that
  ignores the zero cost LangChain marks a cached reply with, which would make the next request miss): every reply of every chat
  model in the process is kept in it, and a request the same as an earlier
  one is answered from the file and not sent: the same reply every time,
  until the file is deleted. The model is LangChain's
  `ChatAnthropic` (`chat_model`, in `llm/`, given the model's id, on the SDK client from `llm/credentials/`),
  which records every API request under the call's LangSmith trace as an LLM
  run with the model that answered and its token counts, when
  `LANGSMITH_TRACING` and `LANGSMITH_API_KEY` are set; with them unset
  nothing is traced.

- `common/`: a top-level package, what the repo's other packages share. Like `agent/` it has its own `pyproject.toml`
  (the project `common`), is a member of the uv workspace, and is imported from the repo root, not built or installed.
  It imports nothing of the repo's other packages; `agent/`, `leak_detection/`, `build_dataset/` and `evaluate/` import
  it. It has three things:

  - `answer_form.py`: the base class of every pydantic model Claude answers in, whole answers and
    their parts alike (`Legislation`, `Windows`, `Leak`): `AnswerForm`, a `BaseModel` that makes a field's docstring its
    description in the JSON schema Claude is sent (`use_attribute_docstrings`). A new answer form extends it.

  - `at_a_glance/`: the At a Glance table of a cost estimate, the one model CBO's table and the
    agent's are both kept in. `AtAGlanceTable` is the table: `periods`,
    the headings of its three columns (CBO's as printed, which are not always one, five and ten years: '2026',
    '2026-2031', '2026-2036'), and three rows, `direct_spending`, `revenues` and `spending_subject_to_appropriation`, each a
    `Windows` (`first`, `five`, `ten`: the amount under each column in millions of dollars, None where it is not
    estimated). The table's row for the deficit is not kept: nothing is scored on it. Claude fills the model in twice,
    told how by each caller's instructions: the writer with the agent's figures (every amount a number, an amount under
    half a million dollars as its estimate), and `read_cbo` with CBO's (an asterisk is 0, "not estimated" is null).
    Beside the model is the figure the agent is scored on, `total_cost`: what a table says the bill costs in all, direct
    spending less revenues (a loss of revenues adds to the cost), plus spending subject to appropriation (`column_cost`, which
    adds up one column). All three are read under one column, the longest period CBO estimates all three rows over: the third
    column, ten years, or the second, five, where one of CBO's amounts under the third is None, as its spending subject to
    appropriation mostly is. So it is given CBO's table with the one it adds up, and the agent's table is added up in the
    column CBO's is. It is None where a row has no amount there. Also there is `amount_text`,
    which writes an amount as a cost estimate's tables do (an amount under half a million dollars as `*`, None as
    "not estimated").

  - `load_jinja_template.py`: `load_jinja_template`, which loads a Jinja template that writes markdown, with `amount_text` as its
    filter `amount`: the writer's `Prediction` loads its page with it, `RunSubAgent` its message and the eval its
    comparison.

- `llm/`: a top-level package, the Claude model and its sign-in, which the
  agent and the eval both use. Like `agent/` it has its own `pyproject.toml`
  (the project `claude-llm`), is a member of the uv workspace, and is
  imported from the repo root, not built or installed. It imports nothing of
  `agent/`. `chat_model` is the chat model of the Claude model it is given, `model.py` names
  the eval's own (`MODEL`: its judge's, the one that reads CBO's estimates and the
  agent's unless `--model` names another; with it `BETAS`, `FALLBACKS`), `LLMError` is what a failed call raises,
  `credentials/` has the signed-in SDK client (`client`) and
  `SharedClientChatAnthropic`, a `ChatAnthropic` on it, and `cache/` has the cache of Claude's replies
  (`response_cache`, a `ReplayableSQLiteCache`, beside it, on a file in the machine's temporary folder), which it
  builds when imported but does not turn on: `agent/build_graph.py` does.

- `web_fetch/`: a top-level package, the web fetch tool the eval gives the
  subagents. Like `agent/` it has its own `pyproject.toml` (the project
  `web-fetch`), is a member of the uv workspace, and is imported from the
  repo root, not built or installed. Nothing in `agent/` imports it, and it
  imports nothing of the repo's other packages. `fetch_page` is the tool itself
  (LangChain's `@tool`, so its name is the function's and its argument is read off it): it fetches a page from this
  machine and answers with its text as Markdown, up to 1,500,000 characters of it (`MAX_CHARS`). The fetching and the
  converting are `page_markdown`'s, beside it, which does them once for a URL: what it answers is kept
  (`diskcache`'s `memoize`, in the folder `web-fetch-markdown` in the machine's temporary folder), because a long PDF takes
  minutes to convert, and the tool takes a lock on the URL (`diskcache`'s `Lock`) so that calls for one URL at the same
  time fetch it once. With a page's text goes a `FetchedPage` (the tool message's `artifact`, which Claude does not see): where
  the request ended and the page's title. A fetch that fails raises (the request's error, of `requests`, or the
  conversion's, of `markitdown`), so LangSmith records the call of the tool as failed. For the run not to end there,
  its caller puts LangChain's `ToolErrorMiddleware` around the tool with `fetch_failure`, beside it, as its `on_error`:
  the words Claude is then told, in a tool message marked an error; any other error it leaves to be raised.
  It knows nothing of bills, blocked sites or judges.

- `leak_detection/`: a top-level package, the middleware the eval puts around that tool, which keeps
  from the subagents the pages that give the answer away. Like `agent/` it has its own `pyproject.toml` (the project
  `leak-detection`), is a member of the uv workspace, and is imported from the
  repo root, not built or installed. Nothing in `agent/` imports it, and it
  imports nothing of `agent/`; of `web_fetch/` it imports `FetchedPage`, by which it tells a page from any other
  tool's answer, and of `common/` `AnswerForm`. Two functions, each a tool-call middleware (LangChain's `@wrap_tool_call`):
  `refuse_blocked_sites`, which does not run a fetch of a URL on a blocked site (`block_url`) and refuses a page a
  request led to on one, and `withhold_leaks`, which has the page judge (`page_leak`, answering with a `Leak`)
  read all of a page fetched (a long one in parts, one call each, for the same reason) and withholds one that
  reports CBO's estimate. Neither has settings of its own: what they go by is the run's context, a `LeakGuard`
  (the bill, the blocked sites, the judge's chat model, so the caller chooses the model and its sign-in, and
  `pages`, the list of every `Page` a subagent asked for, which both add to). The caller lists `withhold_leaks` first,
  so that it is outside the other and the judge is not asked about a page of a blocked site.

- `build_dataset/`: a top-level package, the eval's dataset: its cases, CBO's
  estimates of them, and what builds and publishes it. Like `agent/` it has its own
  `pyproject.toml` (the project `build-dataset`), is a member of the uv workspace, and is
  imported from the repo root, not built or installed. It imports `llm/` and `common/`, and nothing of
  `agent/` or `evaluate/`. No file holds the cases: the LangSmith
  dataset `cbo-cost-estimates-v3` does (not `formula-harness-cbo`, which
  is formula-harness's), an example for each. `sync_dataset` (run on its own: see Commands) adds cases to it from
  CBO's newest estimates, and leaves the examples it already holds as they are: it reads CBO's list of a Congress's
  estimates (the 119th's, or the one `--congress` names: `read_feed`, one request from this machine: cbo.gov answers a script for its list, though not for an estimate's page) and makes a case of each
  estimate, newest first, that is of one bill, is not in the dataset yet, has the text CBO scored of its bill on govinfo.gov (`bill_url_of`, which
  goes by govinfo.gov's record of the bill, a `BillStatus`: its steps in Congress and the printings of its text, read by
  `bill_status_of` with one request from this machine. The text is the printing from the stage the estimate's description
  names, dated on or after the day it names, or, where a committee reported the bill without changing it and that printing
  is not published, the text the committee took up: the bill as introduced, or as the other chamber passed it. An estimate
  of a bill a committee changed is passed over until its report is printed, and a later run tries it again) and, in its At a Glance box, a total cost that is not
  zero (`total_cost`, of `common/at_a_glance/`, the figure the agent is scored on; an estimate CBO gives the three rows together over neither
  period has none and is passed over too). Where the box's spending subject to appropriation over five years, its second column, is not zero, Claude then says whether it is a specified authorization
  (`authorization_source_of`, in `authorization_source/`, which answers with an `AuthorizationSource`: one call of `MODEL` (`chat_model`) for each such case added, sent
  the figure and the estimate in CBO's page, not the bill's text; its system prompt `instructions.md` and its message `prompt.md` are beside it): spending subject to
  appropriation of which more than half is the outlays from amounts named in dollars, by the bill or by the law whose
  authorization it extends to later years. Predicting such a figure is adding the
  amounts up, not estimating, so the case is added all the same, marked, and the experiment leaves it out. Each case is written as it is found (`lang_smith_example`, which answers with a `CaseExample`: its id, `Inputs`, `Expected` and `Metadata`, written as the dict LangSmith takes by `CASE_EXAMPLE_ADAPTER`). Its example's inputs are the `bill` (its number and title), the `version` CBO scored, the
  `bill_url` and the bill's text (`bill_text`), which `bill_text_of` reads
  from there with one request from this machine (`requests`, then
  `markitdown`; a request govinfo.gov sends on to another page is an error: that is its answer for a text it does not
  publish). Its reference output (`Reference`) is
  CBO's estimate: its `cbo_url`, the estimate in its page as Markdown (`page`) and its At a
  Glance box, `cbo` (an `AtAGlanceTable`, of `common/at_a_glance/`: the three column headings as printed and
  three of its rows, a `Windows` each; an asterisk is 0, "not estimated" is null; the row of the deficit is not copied).
  `read_cbo` reads both with one Claude call through the Anthropic client,
  whose one tool is the API's web fetch allowed on cbo.gov only (cbo.gov
  refuses a download from a script here): the page is the text the fetch
  returned (`page_text`), cut down to its section "Estimate" (`estimate_section`: the At a Glance box and the estimate's text, without the site's menus and the sections after it), the box is Claude's copy of it. An example's outputs are an `Expected`
  (`example/expected.py`): the `Reference` and two keys more, which repeat what the box holds for reading in LangSmith
  and which nothing reads back: `CBO_total_cost`,
  the figure the agent is scored on, and `periods`, the box's three column headings. Its
  metadata has the case's id (`case`, the `Estimate`'s `case_id`, made from the bill's number and title, as `hr-2102-sample-act-of-2026`: the example's id, its `example_id`, is derived from it), the `bill`,
  the day CBO `published` the estimate, that figure again and `specified_authorization`, the `AuthorizationSource`'s verdict (false where the spending subject to appropriation is zero): LangSmith's table of the dataset's examples has a column for
  each key of an example's metadata, and none for a key of its outputs, and its examples can be listed by a key of their metadata.
  The examples made before the agent was scored on the total cost were chosen by a headline figure (the change in the deficit over
  ten years or, where that was zero, the spending subject to appropriation over five): they keep the box's row of the deficit,
  that figure (`CBO_estimate`) and two figures scored for a time (`CBO_direct_spending`, `CBO_spending_subject_to_appropriation`), which are passed over when an example is read, and lack `CBO_total_cost`. Where the
  deficit was the headline, no model was asked whether the spending subject to appropriation is a specified authorization.
  Beside `sync_dataset` it has seven folders: `hugging_face/`, which publishes the
  LangSmith dataset as a public one on the Hugging Face Hub (`publish_dataset`, run on its own: see
  Commands): a row for each example (`hub_row_of`, which answers with a `HubRow`), in the split `test`, under the card `README.md`
  beside it; `find_cases/`, what `sync_dataset` finds the cases with (`read_feed`, `is_candidate`,
  `bill_status_of`, `bill_url_of`); `authorization_source/`, `authorization_source_of`; `bill_text/`, `bill_text_of`; `reference/`, the `Reference`;
  `read_cbo/`, which reads the page of CBO's estimate; and `example/`, the example each
  case becomes. Its tests are in `tests/build_dataset/`, laid out the same way.

- `evaluate/`: a top-level package, an evaluation of the whole pipeline against the Congressional
  Budget Office's cost estimates, run as a LangSmith experiment
  (`python -m evaluate`). Like `agent/` it has its own `pyproject.toml` (the project
  `evaluate`), is a member of the uv workspace, and is imported from the repo root, not
  built or installed. It runs over the LangSmith dataset `build_dataset/` builds: an example's inputs are the
  `bill`, its `version`, the `bill_url` and the bill's text, and its outputs an `Expected`, read as the `Reference` it holds (CBO's estimate,
  with its At a Glance table). It runs over the cases whose spending subject to appropriation is not marked a specified
  authorization: `run_experiment` lists the examples whose metadata has `specified_authorization` false (`ESTIMATED`), and
  those marked true only when they are named (`--case`). `run_model`, the target, is one run of the agent (`predict_cost_estimate`)
  on the models the experiment was started with (`--model`, and `--searcher-model` for the searcher, by default the same,
  which `run_experiment` binds to it with `partial`, names the experiment after, following the git branch checked out,
  as `<branch>-<model>-searcher-<searcher model>`, and records in its metadata),
  given the example's bill, version and bill text, with the pages that publish CBO's estimates blocked for
  the subagents (`run_model/blocked.py`), in the searcher's web search too (its `blocked_domains`). They fetch with the
  `fetch_page` tool (in `web_fetch/`), which makes the
  request from this machine (`requests`, through a `requests-cache` session that keeps every page
  in `web-fetch-pages.sqlite` in the machine's temporary folder and never asks for it again, until the file is deleted) and turns the page or PDF into
  Markdown (`markitdown`), which is kept too, in the folder `web-fetch-markdown` beside that file, so a page is converted once. Around it the eval puts three middleware
  (`FETCH_MIDDLEWARE`): innermost `TELL_FETCH_FAILURES` (a `ToolErrorMiddleware` with `fetch_failure`), which answers a fetch
  that failed with why, so a dead link does not end the run though LangSmith shows its fetch as failed, and outside it the two of `leak_detection/`,
  with a `LeakGuard` as the run's context: `refuse_blocked_sites` refuses the blocked sites (`block_url`) and
  `withhold_leaks` withholds any other page that Claude Haiku (the judge `run_model` makes and puts in the guard) finds to report CBO's estimate
  of the bill (`page_leak`, one call per page fetched, or per part of a long one): an article that
  quotes it, say. A page refused either way is listed in the run's `pages` (the guard's),
  with the kind `blocked` or `withheld`, beside the ones read (`fetched`). What the searcher's
  web search returned is not in `pages`, and no judge reads it: only the blocked sites are kept out of it. Its output (`Answer`) is the prediction as markdown, for reading in
  LangSmith (`Prediction.markdown`), the
  `Prediction` (`glance`, whose `table` is the `AtAGlanceTable`) and the pages the subagents asked
  to fetch. With `--no-trace` the experiment is made all the same, with each run's inputs, its `Answer` and the
  evaluator's feedback, but the steps under a run are not sent to LangSmith, which are most of what an experiment
  uploads (every request of every subagent, with the pages it read): `run_model` runs the agent with tracing off
  (LangSmith's `tracing_context`, given `trace`, which `run_experiment` binds to it with the models), and
  `run_experiment` has the evaluator's call of Claude left untraced too (`disable_evaluator_tracing`). Such an
  experiment has no token counts or costs, and records in its metadata that it was not traced (`trace`).
  There is one evaluator, `explain_estimate_difference`. CBO's estimate is the example's reference
  output, so it fetches nothing. `amount_text` (in `common/at_a_glance/`) prints an
  amount under half a million dollars as `*`, as CBO does. `explain_estimate_difference` has Claude explain why the
  agent's total cost of the bill differs from CBO's (`total_cost`, of `common/at_a_glance/`, which adds up CBO's table and the agent's in the same
  way: direct spending less revenues, plus spending subject to appropriation, all three over the longest period CBO estimates
  all three over, ten years or else five): one call of `MODEL`, whichever model the agent used
  (`chat_model`), made by an openevals judge (`create_llm_as_judge`, with
  `Explanation` as its answer form, the explanation alone, so it gives no score), sent the agent's table with its basis (the `Answer`'s
  `markdown`), the two boxes side by side as markdown (`comparison_markdown`, beside it, which fills the Jinja template
  `comparison.md.jinja`: CBO's table on the left, the agent's on the right, each under its own column headings, an empty column between them, in one markdown table), the two totals and the page of CBO's estimate
  (the `Reference`'s `page`). It gives one feedback, `total_cost_difference`, which has the base-10 logarithm of the factor between the
  agent's total and CBO's (the larger over the smaller, so never negative: 0.3 where one is twice the other, 1 where
  ten times) as its score (`estimate_error`, worked out in code, not
  by Claude; an amount under half a million dollars counts as half a million, and where one is a cost and
  the other a saving the logarithms of the two factors from half a million are added: `signed_log`, beside it), and as its comment, as markdown, a header with the two totals (`dollars_text`, beside it), the two boxes side by side (the same markdown Claude is sent), then the explanation. Where either total is
  missing (None: CBO estimates the three rows together over neither period) the feedback has no score and a comment that says why, and Claude is not called. Its system prompt
  (`instructions.md`) and its message (`prompt.md`) are beside it. A run that failed gets the same: no score, and a comment that says it failed. The eval's files are in two
  folders: `run_model/` (the target, its `Answer`,
  the blocked pages and `Failed`, what an evaluator gets as
  the outputs of a run that failed) and `judges/`, whose one folder, `estimate/`, has the evaluator and what it uses. LangSmith passes an evaluator dicts; pydantic's `validate_call`
  on it builds its `Answer` (or `Failed`) and `Reference` from them. Only what starts the experiment (`main`,
  `run_experiment`, `log_progress`) is at the top. The eval's tests are in `tests/evaluate/`, laid out the same way.

- `quick_eval.ps1`: at the repo's root, a PowerShell script that runs the eval (`python -m evaluate`) on Claude Haiku
  over six cases it names with `--case` (see Commands). No code picks them: the list is in the script, and a case
  taken out of the dataset must be taken out of it by hand.

- `docs/`: one static page, `output_renderer.html`, LangSmith's custom output rendering for the eval's dataset
  (set by hand on the dataset in LangSmith, as the page's URL: no code here sets it). LangSmith shows it in a frame in
  place of a run's outputs and of an example's reference outputs, and posts it the outputs (`window.postMessage`):
  it draws an `Answer`'s table and an `Expected`'s box as the same At a Glance table, so the two read side by side
  in an experiment, with the basis and the pages under the agent's and a link to CBO's estimate and its text under
  CBO's. It has its own list of the table's rows and its own copy of `amount_text`, and still draws a run made before the
  prediction had a `table` of its own (its rows beside its basis, its headings worked out from its `first_year`). The evaluator's feedback is not sent to it. No test
  covers it.

- `tests/`: pytest unit tests, in folders named after the packages
  they cover (`agent/`, `common/`, `llm/`, `web_fetch/`, `leak_detection/`, `build_dataset/` and `evaluate/`), one file per function
  tested. Nothing in them leaves the machine: `FakeChatModel` stands in for
  the chat model, and the `no_response_cache` fixture (`conftest.py`) turns
  off the response cache `agent/build_graph.py` sets. The helpers they share sit
  at the top of `tests/`: `sample_glance` (a prediction with a figure in every row of its table), `sample_answer`, `sample_cbo`, `sample_reference`, `sample_tool_call` (a tool call as a middleware is handed it) and `FakeFetch` (a tool, as a middleware's handler).

## Commands

```powershell
# install / sync dependencies (pyproject.toml + uv.lock)
uv sync

# add a dependency (one that agent/, common/, llm/, web_fetch/, leak_detection/, build_dataset/ or
# evaluate/ imports goes in its own pyproject.toml)
uv add <package>
uv add --package formula-harness-agent <package>
uv add --package common <package>
uv add --package claude-llm <package>
uv add --package web-fetch <package>
uv add --package leak-detection <package>
uv add --package build-dataset <package>
uv add --package evaluate <package>

# run the unit tests (no AWS or Anthropic credentials needed)
uv run pytest

# run the CBO eval as a LangSmith experiment (needs LANGSMITH_API_KEY and
# ANTHROPIC_API_KEY in .env; every case is one run of the agent: its four
# subagents, then one Claude call that explains how its total cost of the bill
# differs from CBO's). It runs the cases not
# marked a specified authorization: one whose spending subject to appropriation
# is the spending of amounts the law names is run only when named. --case <id> runs one case, --limit <n> runs at most n cases
# (the first n as LangSmith lists them), --repetitions <n> repeats each
# (a repetition is the first run's replies again, from the response cache),
# --model <id> has the agent use that Claude model (default: MODEL, in
# llm/model.py), --searcher-model <id> has the researcher's searcher use that
# one (default: --model's); the judge's model stays MODEL. --no-trace sends
# LangSmith each run's inputs, answer and feedback only, not the steps under
# it (the subagents' requests, their fetches, the evaluator's call): less to
# upload, and no token counts or costs in the experiment
uv run --env-file .env python -m evaluate

# run the eval over six cases only, on Claude Haiku: a quick check of a change to
# the agent. The six are named in the script: cases CBO scored at $1 billion or
# more whose bills are short, and which differ in the rows they change and in
# which direction. All six run at once, so they take as long as the slowest.
# Arguments are passed on to the eval, so --no-trace works here too
.\quick_eval.ps1

# add cases to the eval's LangSmith dataset from CBO's newest cost estimates:
# one request reads CBO's list of them, then one Claude call reads
# each estimate tried (the estimate in its page, as Markdown, and its At a Glance box),
# and most are passed over (no budgetary effect). One Claude call more for each case
# added with spending subject to appropriation says whether it is a specified authorization. The bill's text of each case
# added is read from govinfo.gov. --congress <n> reads that Congress's list
# (default: 119). The experiment does not sync the dataset itself
uv run --env-file .env python -m build_dataset.sync_dataset --count 10

# publish the LangSmith dataset as a public dataset on the Hugging Face Hub
# (needs LANGSMITH_API_KEY in .env and a Hugging Face login that may write:
# `uv run hf auth login`). Run it after syncing the dataset
uv run --env-file .env python -m build_dataset.hugging_face.publish_dataset --repo <user>/cbo-cost-estimates

# lint (requires docstrings on public classes and functions)
uv run ruff check

# type-check agent/, common/, llm/, web_fetch/, leak_detection/, build_dataset/ and evaluate/ (pyright strict mode: any violation fails).
# After editing Python, fix every error it reports before finishing
uv run pyright
```

When Claude runs an experiment:

- Never delete it from LangSmith, even a trial, partial or failed one.
- Its name must start with `claude-run-`, so it can be told from the user's own
  (`claude` alone is in every name, from the model's id). `run_experiment` adds
  this when `CLAUDECODE` is set, as it is in Claude Code's shells. An
  experiment started any other way must be given the prefix by hand.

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

Document a class's field in a docstring of its own, a string on the line
after the field, not in a comment above it or an `Attributes:` section of
the class's docstring: VS Code shows it when the field is hovered over.

One expression per line: don't nest a call inside another call's arguments.
Assign the inner result to a named variable on its own line first, so
`proposal = llm.propose(question)` then `names = formula.variables(proposal.expression)`,
not `formula.variables(llm.propose(question).expression)`.
