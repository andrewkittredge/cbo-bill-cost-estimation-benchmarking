# subagents

The four subagents the graph runs, one for each step of the process
the Congressional Budget Office says its analysts follow. The folders are
numbered in the order the graph runs them.

| Folder | Step in CBO's paper | Name (node and subagent) | Sent | Web | Answer |
|---|---|---|---|---|---|
| `step_1_reader/` | Understand the Legislative Language | `reader` | the bill and version | `fetch_page` | `Legislation` |
| `step_2_researcher/` | Research Potential Effects | `researcher` | the bill and version, the legislation | `fetch_page`; `web_search` through the `searcher`, which reads pages through the `page_reader` | `Research` |
| `step_3_analyst/` | Analyze and Quantify Effects | `analyst` | the bill and version, the legislation, the research | none | `Effects` |
| `step_4_writer/` | Communicate Results | `writer` | the bill and version, the legislation, the effects | none | `Prediction` |

## How they were built

**The source.** The steps are those of
[How CBO Prepares Cost Estimates](https://www.cbo.gov/publication/53519)
(February 2018), under "How Does CBO Develop Cost Estimates?" (pages 2 to 4
and Figure 2). The paper was read in a browser: cbo.gov refuses a download
from a script. CBO published an updated version in 2023, which these were
not built from.

**What they replaced.** One subagent, the estimator (`estimates_bill`), used
to do everything: read the bill, research it, do the arithmetic and write
the table. Each of the four was made by taking the paper's account of its
step and the part of the estimator's prompt that belonged to that step. No
rule of the estimator's prompt was dropped; each went to one step.

| Step | From the paper | From the estimator's prompt |
|---|---|---|
| 1 | Study the text and how it changes current law; go by what is written, not intent, because the text governs how an agency carries it out; find the provisions that might change the budget, the less obvious ones too (conveying property that earns income, leases, loan terms), and those that change nothing | Read the bill's text; the three rows; the timing rule that sets `first_year`; no search, only `fetch_page` |
| 2 | Whom analysts ask (agencies, committee and sponsors' staff, states, industry, interest groups, think tanks, academia) and what they read (academic research, historical data, public government data) | Agency sources first, then similar programs and research; what an amount turns on in each row (caseloads, take-up, unit costs, appropriations, how fast money is spent) |
| 3 | The factors to account for: dates of enactment and whether schedules are feasible, benefit formulas and eligibility, how states, industries and people respond, whether authority is sufficient, triggers, unintended effects; point estimates at the middle of the range | Measure against current law; year by year for ten years, then the three periods; "such sums" and the spend-out of appropriations; the 25 percent offset on fees and penalties; what CBO leaves out by convention |
| 4 | Clear and concise; the basis gives the probable timing, data sources, key elements of the analysis and significant sources of uncertainty | The table's form; the basis worded as a cost estimate words it; no recommendation |

**What the paper has that these do not.** An analyst asks people: agency
staff, the bill's sponsors, outside experts. These subagents can only read
what has been published: the reader only pages whose address it can work
out, the researcher also what its searcher's web searches find.
The paper's step three also covers mandates on state, local and tribal
governments and the private sector, which At a Glance does not show, so
they are left out. Step four here writes the table and its basis, not a
whole cost estimate.

**How one step reaches the next.** A LangGraph graph
(`../build_graph.py`) runs the four in a fixed order: a node for each, and
no model that decides whom to call. The graph's state (`EstimateState`, in
`../models/`) holds the bill, its version, its text and each step's answer
once it is given. A node (`RunSubAgent`, in `run_sub_agent.py`) runs its
subagent on one message (`prompt.md.jinja`): the bill's number and title and its
version, then the answers of the earlier steps that step needs, each as JSON
in tags named for it (`<legislation>`, `<research>`, `<effects>`). The JSON
is written out in code from the answer the earlier subagent gave, so no
figure or word of it changes on the way. Step two is sent step one's
answer; step three, the answers of one and two; step four, the answers of
one and three. A subagent sees nothing else of the run. Each step runs once
for the whole bill, not once for each provision.

An earlier version had a deep agent over the four, which called each
through its `task` tool and typed the answers of earlier steps into the
next one's description. The graph replaced it: the order never varied, and
nothing checked its copies.

**The answer forms.** Each subagent answers in a pydantic model, given to
it as its response format
(`ProviderStrategy`), so the next step is sent fields and not prose. A form
is in its subagent's folder, with its parts: `Legislation`, `Provision` and
`Row` in `step_1_reader/`, `Effects`
and `Effect` in `step_3_analyst/`, `Prediction` and its template in
`step_4_writer/`, `PageAnswer` and `Passage` in `page_reader/`.
The prediction's table, an `AtAGlanceTable`, and its rows, a `Windows`
each, are in the repo's `common/at_a_glance/`, which the eval's dataset keeps CBO's
table in too. The analyst's `Effect` takes its `Row` from the reader's
folder and its `Windows` from there. Beside it in `common/` is `load_jinja_template`,
which loads a Jinja template that writes markdown: `Prediction`,
`RunSubAgent` and the eval load theirs with it.
`Research` and its `Finding`, which the
researcher and the searcher both answer in, are in no subagent's folder but
in `../models/`. The
description Claude sees of each field is the field's docstring. A
provision's `row` is a `Row`, or null when it would not change the budget;
a provision that changes two rows is listed twice.

**The bill's text.** The caller gives the text, and each node puts it in
the file `/bill.md` among the files its subagent starts with (`read_file`
is one of the file tools `deepagents` gives each). Step one reads all of
it, so it no longer fetches the bill. Steps two and three read the parts a
provision's account leaves unclear, and step three goes by the text over
that account. Step four does not read it: it estimates nothing. A subagent
starts with that one file: what another wrote to its own files does not
reach it.

**The tools.** Steps one and two are given the caller's fetch tool (`fetch_page`),
step one's only way to the web. Step two does not search itself: it hands
each search to a subagent of its own, the searcher
(`searcher/`), with the `task` tool `deepagents` gives a
deep agent that has subagents. It sends the searcher one question a call,
several at once when they do not turn on one another. The searcher is given
the caller's `web_search`, the API's web search, which Anthropic's servers
run: it searches to find a page, then hands the page to a subagent of its
own, the page reader (`page_reader/`), and answers in step two's own form, a
`Research`, which step two is sent as JSON. So the search results, which are
long, stay out of step two's conversation, and the pages, which are longer,
out of the searcher's.

The page reader is sent one page's address and one question. It has the
fetch tool, reads all of the page and answers in a form of its own, a
`PageAnswer`: what the page covers, the passages that bear on the question,
word for word, each with the context it takes to judge it and the values it
gives, and links worth following. It takes the values out itself because it
sees the table a figure is in, with its headings and units, and the searcher
would have only the row. The searcher judges whether a value is the one asked
for, with the passage to check it by. The page reader reads the page, and
does not search it for words, because a document may call what is asked for by another name. `deepagents` puts a
tool's answer of more than some 80,000 characters in a file, for a subagent
to search and read in parts; that is turned off for the page reader.

A page of more than 150,000 characters is read in parts (`read_in_parts`, a
`@wrap_model_call` middleware in `page_reader/read_in_parts.py`), because Claude Haiku's price per token is
five times higher for a prompt of more than 100,000 tokens. Each part goes in
a request of its own, side by side, with the question and none of the other
parts, and repeats the last 10,000 characters of the part before it, so a
table cut in two usually keeps its headings. The answers are joined in code:
every passage is kept, in the order of the page. A part Claude declines to
read is left out, and `covers` says so. Until
December 2026 the searcher fetched pages itself and was given the first
200,000 characters of each: of the 43 pages the searchers of one run read,
12 were cut off. Agencies' budget justifications run to several times that.

Steps three and four are given no tools but the
file tools, so the analyst works only from the bill's text and what the
first two found. The searcher is told to report only what is in a passage the
page reader gave it, not what a search result says; where that falls short, step three uses its own judgment and says
so in its `method`.

**The code.** Each is a deep agent of its own (`create_deep_agent`): a
name, the system prompt (the `instructions.md` beside it), its tools and
the response format. Each is built by a function of the chat model
(`reader_sub_agent`, `researcher_sub_agent`, `analyst_sub_agent`,
`writer_sub_agent`); the first two take the fetch tool as well, with the
caller's middleware for the subagents that fetch, and the
researcher's the search tool, which it passes on to the searcher
(`searcher_sub_agent`). The page reader is given that middleware too, after its own. The page reader (`page_reader_sub_agent`) is a
declarative `SubAgent` of `deepagents`; the searcher, which has a subagent of
its own, has to be a deep agent already built, a `CompiledSubAgent`.
`../build_graph.py` builds all four on one model and gives each to a node;
the researcher's searcher and its page reader it builds on the model the
caller names for them, which may be a cheaper one.
Only the page reader is given middleware, to have all of a page, a long one
in parts: the others
have what `deepagents` adds by default.
`../build_graph.py` turns off the general-purpose subagent a deep agent
would otherwise have, so only the researcher can hand work on, and only to
the searcher, which can hand it on only to the page reader.

## What is not checked

Nothing in the code checks a step's arithmetic.
