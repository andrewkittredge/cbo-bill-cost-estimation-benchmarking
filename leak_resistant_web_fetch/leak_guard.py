from collections.abc import Sequence
from dataclasses import dataclass, field

from langchain_core.language_models import BaseChatModel

from leak_resistant_web_fetch.page import Page


@dataclass
class LeakGuard:
    """What `withhold_leaks` goes by in one run, and its record of the run's pages.

    The run's context: the caller gives it to the run (`invoke`'s `context`),
    and LangGraph hands it to the middleware with each tool call.
    """

    bill: str
    """The bill the agent is estimating, its number and title: the judge is
    told it, so it knows whose estimate to look for."""

    blocked_domains: Sequence[str]
    """The sites that may not be fetched, as domains ('example.com') or
    domains with a path ('example.com/reports'). A URL with one anywhere in
    it is refused (see `block_url`)."""

    judge: BaseChatModel
    """The chat model that reads every page fetched and says whether it gives
    the answer away: the caller's, signed in as the caller chooses."""

    pages: list[Page] = field(default_factory=list[Page])
    """Every page asked for that a site answered with, or that was refused,
    in the order the answers came: the record of what the run read. Empty to
    begin with, and added to by each fetch."""
