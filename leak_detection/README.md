# leak_detection

Middleware for an agent that must not be shown the answer it is asked to
work out. The CBO eval puts it around the fetch tool of the agent's
subagents (`fetch_page`, of `web_fetch/`), so they cannot read the
Congressional Budget Office's own estimate of the bill they are estimating.
(The searcher, which the researcher hands its web searches to, has the API's
web search, which middleware does not see: the eval blocks the same sites in
it, and no judge reads its results. It has the pages it finds read by a
subagent that has the fetch tool, and this middleware.)

Two functions, each a LangChain tool-call middleware (`@wrap_tool_call`),
one for each way a page can give the answer away:

1. **Blocked sites: `refuse_blocked_sites`.** A URL on one of the caller's
   blocked sites is not requested (`block_url`). A redirect that ends on one
   is refused too.
2. **A judge: `withhold_leaks`.** Every page fetched is read by a chat model
   the caller passes in, which says whether the page reports CBO's estimate
   of the bill (`page_leak`, answering with a `Leak`). If it does, the page
   is withheld.

Either way Claude is told why it got no page and to use other sources.

Neither fetches anything, and neither is given the tool: each tells a page by
the `FetchedPage` that goes with the tool's answer, and passes every other
answer on as it is.

## Using it

```python
from langchain.agents.middleware import ToolErrorMiddleware

from agent.predict_cost_estimate import predict_cost_estimate
from leak_detection.leak_guard import LeakGuard
from leak_detection.refuse_blocked_sites import refuse_blocked_sites
from leak_detection.withhold_leaks import withhold_leaks
from web_fetch.fetch_failure import fetch_failure
from web_fetch.fetch_page import fetch_page

guard = LeakGuard(bill, blocked_domains=["cbo.gov"], judge=judge)
tell_failures = ToolErrorMiddleware(fetch_failure, tools=[fetch_page])
middleware = [withhold_leaks, refuse_blocked_sites, tell_failures]
glance = predict_cost_estimate(..., fetch_page, search, middleware, guard)
```

The third is not of this package: `fetch_page` raises when a fetch fails, and
it answers the call with why (see `web_fetch/`). It goes last, inside the two,
which are then handed an answer and never an exception.

The two functions have no settings of their own. What they go by in a run is
its `LeakGuard`, which the caller gives the run as its context (LangGraph's
`invoke(..., context=guard)`, which `predict_cost_estimate` does) and
LangGraph hands them with each tool call:

- `bill` is the bill's number and title, so the judge knows whose estimate to look for.
- `blocked_domains` are domains (`cbo.gov`) or domains with a path
  (`congress.gov/congressional-report`). A URL with one anywhere in it is
  blocked: the site's subdomains, and an archived copy of one of its pages.
- `judge` is any LangChain chat model. The eval passes Claude Haiku.

**The order matters.** The first in the list is the outermost. With
`withhold_leaks` first, a call goes: blocked site? fetch, blocked redirect?
judge. The other way round, a page that leads to a blocked site would be
judged, and recorded, before it is refused.

After the run, `guard.pages` lists every page asked for, each a `Page` of
kind `fetched`, `blocked` or `withheld`. A fetch that failed is not listed.

## Files

| File | What it holds |
|---|---|
| `refuse_blocked_sites.py` | `refuse_blocked_sites`, the middleware that refuses blocked sites |
| `withhold_leaks.py` | `withhold_leaks`, the middleware that has the judge read each page |
| `leak_guard.py` | `LeakGuard`, a run's settings and its record of pages |
| `block_url.py` | `block_url`, whether a URL is on a blocked site |
| `page_leak.py` | `page_leak`, the judge's call, with the message it is sent |
| `instructions.md` | The judge's system prompt |
| `leak.py` | `Leak`, the judge's verdict and its reason |
| `page.py` | `Page`, the record of one page asked for |

## Limits

- The judge reads all that Claude would be given of a page: the text of the
  tool's answer, at most the first 1,500,000 characters of the page (some
  600,000 tokens). So nothing reaches Claude unjudged.
- The judge reads a page of more than 150,000 characters in parts, one call
  each, because Claude Haiku's price per token is five times higher for a
  prompt of more than 100,000 tokens. One part that reports the estimate
  withholds the page. It judges each part without seeing the others.
- The judge is a model: it can pass a page that leaks, or withhold one that
  does not.
- There is one judge call per page fetched, or per part of a long one.
- A page is read from the fetch tool's cache as it is from its site: both
  checks are made on it either way.

## What it depends on

Its own libraries, listed in `pyproject.toml` here (the project
`leak-detection`, a member of the repo's uv workspace),
`web_fetch/`, for `FetchedPage`, and `answer_form/`, for `AnswerForm`, which
`Leak` extends. It imports nothing from `agent/`, `llm/` or `evaluate/`. Its
tests are in `tests/leak_detection/`.
