from dataclasses import dataclass


@dataclass
class FetchedPage:
    """A page `fetch_page` fetched: what its result says of it beside its text."""

    url: str
    """Where the request ended: the URL asked for or, after a redirect, the
    one it led to."""

    title: str
    """The page's title. Empty if it gave none."""
