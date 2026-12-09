from dataclasses import dataclass


@dataclass
class Page:
    """A web page a subagent asked `FetchPage` for."""

    url: str
    # Empty if the page gave none, or it was not requested.
    title: str
    # What became of it: 'fetched' (Claude read it), 'blocked' (its site may
    # not be fetched) or 'withheld' (it reports CBO's estimate of the bill).
    kind: str
