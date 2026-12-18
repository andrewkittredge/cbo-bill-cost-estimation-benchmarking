from dataclasses import dataclass


@dataclass
class Page:
    """A web page a subagent asked `FetchPage` for."""

    url: str

    title: str
    """The page's title. Empty if the page gave none, or it was not
    requested."""

    kind: str
    """What became of the page: 'fetched' (Claude read it), 'blocked' (its site
    may not be fetched) or 'withheld' (it reports CBO's estimate of the
    bill)."""
