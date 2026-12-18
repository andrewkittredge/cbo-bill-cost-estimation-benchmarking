# leak_resistant_web_fetch

A web fetch tool for an agent that must not be shown the answer it is asked
to work out. The CBO eval gives it to the agent's subagents as their way to read
the web, so they cannot read the Congressional Budget Office's
own estimate of the bill it is estimating. (The searcher, which the
researcher hands its web searches to, has the API's web search, which
this tool does not cover: the eval blocks the same sites in it, and no
judge reads its results. It has the pages it finds read by a subagent that
has this tool.)

`FetchPage` fetches a page from this machine and returns its text as
Markdown, unless the page would give the answer away:

1. **Blocked sites.** A URL on one of the caller's blocked sites is not
   requested (`block_url`). A redirect that ends on one is refused too.
2. **A judge.** Every other page is read by a chat model the caller passes
   in, which says whether the page reports CBO's estimate of the bill
   (`page_leak`, answering with a `Leak`). If it does, the page is withheld.

Either way Claude is told why it got no page and to use other sources.

Pages are cached (`requests-cache`): each one a site answered with is kept in
`leak-resistant-web-fetch-pages.sqlite`, in the machine's temporary folder, and
never requested again, so a run repeated reads the same pages. Both checks are
still made on a page from the cache. A failed request is not kept. Delete the
file for fresh pages.

## Using it

```python
from langchain_core.tools import StructuredTool

from leak_resistant_web_fetch.fetch_args import FetchArgs
from leak_resistant_web_fetch.fetch_page import (
    TOOL_DESCRIPTION,
    TOOL_NAME,
    FetchPage,
)

fetch = FetchPage(bill, blocked_domains=["cbo.gov"], judge=judge)
tool = StructuredTool.from_function(
    func=fetch, name=TOOL_NAME, description=TOOL_DESCRIPTION, args_schema=FetchArgs
)
```

- `bill` is the bill's number and title, so the judge knows whose estimate to look for.
- `blocked_domains` are domains (`cbo.gov`) or domains with a path
  (`congress.gov/congressional-report`). A URL with one anywhere in it is
  blocked: the site's subdomains, and an archived copy of one of its pages.
- `judge` is any LangChain chat model. The eval passes Claude Haiku.

After the run, `fetch.pages` lists every page asked for, each a `Page` of
kind `fetched`, `blocked` or `withheld`. A fetch that failed is not listed.

## Files

| File | What it holds |
|---|---|
| `fetch_page.py` | `FetchPage`, and the tool's name and description |
| `fetch_args.py` | `FetchArgs`, the tool's arguments, which every call is checked against |
| `block_url.py` | `block_url`, whether a URL is on a blocked site |
| `page_leak.py` | `page_leak`, the judge's call, with its prompt |
| `leak.py` | `Leak`, the judge's verdict and its reason |
| `page.py` | `Page`, the record of one page asked for |

## Limits

- The judge reads at most the first 1,500,000 characters of a page (some
  600,000 tokens), and Claude is given the same text, so nothing reaches
  Claude unjudged. An agent that is to read such a page in one go needs a
  context window of a million tokens.
- The judge reads a page of more than 150,000 characters in parts, one call
  each, because Claude Haiku's price per token is five times higher for a
  prompt of more than 100,000 tokens. One part that reports the estimate
  withholds the page. It judges each part without seeing the others.
- The judge is a model: it can pass a page that leaks, or withhold one that
  does not.
- There is one judge call per page fetched, or per part of a long one.

## What it depends on

Its own libraries, listed in `pyproject.toml` here (the project
`leak-resistant-web-fetch`, a member of the repo's uv workspace). It imports
nothing from `agent/`, `llm/` or `evaluate/`. Its tests are in
`tests/leak_resistant_web_fetch/`.
