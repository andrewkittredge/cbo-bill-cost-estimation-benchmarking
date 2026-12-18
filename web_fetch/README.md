# web_fetch

A web fetch tool for an agent: `fetch_page` fetches the page or document
(HTML, PDF) at a URL from this machine and returns its text as Markdown
(`markitdown`). The agent's subagents read the web with it.

It knows nothing of what its caller may want kept from the agent: that is
done around it, by middleware (see `leak_resistant_web_fetch/`).

## Using it

`fetch_page` is a LangChain tool as it is (`@tool`), to pass to an agent:

```python
from web_fetch.fetch_page import fetch_page

glance = predict_cost_estimate(..., fetch_page, search, [], None)
```

What Claude is told is the page's text, or why the fetch failed. With the
text, unseen by Claude, goes a `FetchedPage` (the tool message's `artifact`):
where the request ended, after any redirect, and the page's title. A fetch
that failed has none. Middleware around the tool tells a page by it.

## Files

| File | What it holds |
|---|---|
| `fetch_page.py` | `fetch_page`, the tool, with its description |
| `fetched_page.py` | `FetchedPage`, what goes with a page's text |

## Worth knowing

- **Cache.** Pages are cached (`requests-cache`): each one a site answered
  with is kept in `web-fetch-pages.sqlite`, in the machine's temporary folder,
  and never requested again, so a run repeated reads the same pages. A failed
  request is not kept. Delete the file for fresh pages.
- **Length.** Claude is given at most the first 1,500,000 characters of a
  page (some 600,000 tokens). An agent that is to read such a page in one go
  needs a context window of a million tokens.
- **Dependencies.** Listed in `pyproject.toml` here (the project `web-fetch`,
  a member of the repo's uv workspace). It imports nothing from the repo's
  other packages. Its tests are in `tests/web_fetch/`.
