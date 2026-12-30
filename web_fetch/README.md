# web_fetch

A web fetch tool for an agent: `fetch_page` fetches the page or document
(HTML, PDF) at a URL from this machine and returns its text as Markdown
(`markitdown`). The agent's subagents read the web with it.

It knows nothing of what its caller may want kept from the agent: that is
done around it, by middleware (see `leak_detection/`).

## Using it

`fetch_page` is a LangChain tool as it is (`@tool`), to pass to an agent,
with LangChain's `ToolErrorMiddleware` around it:

```python
from langchain.agents.middleware import ToolErrorMiddleware

from web_fetch.fetch_failure import fetch_failure
from web_fetch.fetch_page import fetch_page

tell_failures = ToolErrorMiddleware(fetch_failure, tools=[fetch_page])
glance = predict_cost_estimate(..., fetch_page, search, [tell_failures], None)
```

What Claude is told is the page's text. With the text, unseen by Claude,
goes a `FetchedPage` (the tool message's `artifact`): where the request
ended, after any redirect, and the page's title. Middleware around the tool
tells a page by it.

A fetch that fails raises: the request's error (`requests.RequestException`:
no answer, or a site's 404) or the conversion's (`MarkItDownException`: a PDF
over markitdown's limits). LangSmith then shows the call of the tool as
failed, with the traceback. Without the middleware the agent's run ends
there. With it the call is answered with why the fetch failed
(`fetch_failure`), in a tool message marked an error, and the run goes on;
any other error is still raised. It goes last in an agent's middleware, so
that any other around the tool is handed an answer, not an exception.

## Files

| File | What it holds |
|---|---|
| `fetch_page.py` | `fetch_page`, the tool, with its description |
| `page_markdown.py` | `page_markdown`, which fetches a page and converts it, once, with the two caches |
| `fetched_page.py` | `FetchedPage`, what goes with a page's text |
| `fetch_failure.py` | `fetch_failure`, what Claude is told of a fetch that failed: the `on_error` of a `ToolErrorMiddleware` |

## Worth knowing

- **Cache.** Pages are cached (`requests-cache`): each one a site answered
  with is kept in `web-fetch-pages.sqlite`, in the machine's temporary folder,
  and never requested again, so a run repeated reads the same pages. A failed
  request is not kept. A page's Markdown is cached too (`diskcache`), in the
  folder `web-fetch-markdown` beside that file, by its URL: a long PDF takes
  minutes to convert, and is converted once. Calls for one URL at the same
  time take turns (`diskcache`'s `Lock`), so the page is fetched by the first
  and the others are answered with what it kept. Delete the file and the
  folder for fresh pages; delete the folder alone to convert the same pages
  again.
- **Length.** Claude is given at most the first 1,500,000 characters of a
  page (some 600,000 tokens). An agent that is to read such a page in one go
  needs a context window of a million tokens.
- **Dependencies.** Listed in `pyproject.toml` here (the project `web-fetch`,
  a member of the repo's uv workspace). It imports nothing from the repo's
  other packages. Its tests are in `tests/web_fetch/`.
