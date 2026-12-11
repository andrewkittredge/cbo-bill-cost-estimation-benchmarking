# subagents

The four subagents the deep agent calls, one for each step of the process
the Congressional Budget Office says its analysts follow. The folders are
numbered in the order the agent calls them.

| Folder | Step in CBO's paper | `task` name | Web | Answer |
|---|---|---|---|---|
| `step_1_reader/` | Understand the Legislative Language | `understands_legislation` | `web_fetch` | `Legislation` |
| `step_2_researcher/` | Research Potential Effects | `researches_effects` | `web_fetch` | `Research` |
| `step_3_analyst/` | Analyze and Quantify Effects | `quantifies_effects` | none | `Effects` |
| `step_4_writer/` | Communicate Results | `communicates_results` | none | `AtAGlanceTable` |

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
| 1 | Study the text and how it changes current law; go by what is written, not intent, because the text governs how an agency carries it out; find the provisions that might change the budget, the less obvious ones too (conveying property that earns income, leases, loan terms), and those that change nothing | Read the bill's text; the three rows; the timing rule that sets `first_year`; no search, only `web_fetch` |
| 2 | Whom analysts ask (agencies, committee and sponsors' staff, states, industry, interest groups, think tanks, academia) and what they read (academic research, historical data, public government data) | Agency sources first, then similar programs and research; what an amount turns on in each row (caseloads, take-up, unit costs, appropriations, how fast money is spent) |
| 3 | The factors to account for: dates of enactment and whether schedules are feasible, benefit formulas and eligibility, how states, industries and people respond, whether authority is sufficient, triggers, unintended effects; point estimates at the middle of the range | Measure against current law; year by year for ten years, then the three periods; "such sums" and the spend-out of appropriations; the 25 percent offset on fees and penalties; what CBO leaves out by convention |
| 4 | Clear and concise; the basis gives the probable timing, data sources, key elements of the analysis and significant sources of uncertainty | The table's form; the basis worded as a cost estimate words it; no recommendation |

**What the paper has that these do not.** An analyst asks people: agency
staff, the bill's sponsors, outside experts. These subagents can only read
what has been published, and only pages whose address they can work out.
The paper's step three also covers mandates on state, local and tribal
governments and the private sector, which At a Glance does not show, so
they are left out. Step four here writes the table and its basis, not a
whole cost estimate.

**How one step reaches the next.** A subagent sees only the description of
the `task` call that started it, so the deep agent carries the answers
forward: each description is the person's request, word for word, then the
JSON answers of the earlier steps that step needs (see
`../instructions.md`). Step two is sent step one's answer; step three, the
answers of one and two; step four, the answers of one and three. Each step
runs once for the whole bill, not once for each provision.

**The answer forms.** Each subagent answers in a pydantic model
(`../models/`), given to it as its response format
(`ProviderStrategy`), so the next step is sent fields and not prose. The
description Claude sees of each field is the field's docstring. A
provision's `row` is a `Row`, or null when it would not change the budget;
a provision that changes two rows is listed twice.

**The bill's text.** The caller gives the text, and
`predict_cost_estimate` puts it in the file `/bill.md` among the files the
run starts with, which every subagent has (`read_file` is one of the file
tools `deepagents` gives each). Step one reads all of it, so it no longer
fetches the bill. Steps two and three read the parts a provision's account
leaves unclear, and step three goes by the text over that account. Step
four does not read it: it estimates nothing.

**The tools.** Steps one and two are given the caller's `web_fetch` tool,
their only way to the web. Steps three and four are given no tools
(`tools=[]`; left out, a subagent would take the agent's), so the analyst
works only from the bill's text and what the first two found. Step two is told to report only
what it read on a page it fetched; where that falls short, step three uses
its own judgment and says so in its `method`.

**The code.** Each is a `deepagents` `SubAgent`: a name, the description the
agent reads when choosing whom to call, the system prompt (the
`instructions.md` beside it) and the response format. The first two are
functions of the fetch tool (`reader_sub_agent`, `researcher_sub_agent`);
the last two need nothing, so they are constants (`ANALYST_SUB_AGENT`,
`WRITER_SUB_AGENT`). `../build_deep_agent.py` passes all four to
`create_deep_agent`. None is given a model or middleware: each takes the
agent's model and what `deepagents` adds by default, and none can hand work
on.

## What is not checked

Nothing in the code checks a step's arithmetic, or the agent's copy of one
step's answer into the next step's description.
