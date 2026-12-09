from dataclasses import dataclass


@dataclass
class Page:
    """A web page the agent retrieved while answering."""

    url: str
    # Empty if the page gave none.
    title: str
    # How the agent got it: 'search result' (a hit a search returned, which
    # Claude was shown an excerpt of) or 'fetched' (a page it read in full).
    # A caller's own fetch tool (see `search_tools`) may give other kinds for
    # pages Claude asked for and did not get: `FetchPage` gives 'blocked'
    # and 'withheld'.
    kind: str
