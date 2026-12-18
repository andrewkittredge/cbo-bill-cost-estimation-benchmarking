from dataclasses import dataclass
from functools import partial

import pytest
from langchain_core.language_models import BaseChatModel

from leak_resistant_web_fetch import withhold_leaks as module
from leak_resistant_web_fetch.leak import Leak
from leak_resistant_web_fetch.leak_guard import LeakGuard
from leak_resistant_web_fetch.page import Page
from leak_resistant_web_fetch.refuse_blocked_sites import (
    BLOCKED_TEXT,
    refuse_blocked_sites,
)
from leak_resistant_web_fetch.withhold_leaks import WITHHELD_TEXT, withhold_leaks
from tests.fake_chat_model import FakeChatModel
from tests.fake_fetch import FakeFetch
from tests.sample_tool_call import sample_tool_call
from web_fetch.fetched_page import FetchedPage

BILL = "H.R. 1, Sample Act"
URL = "https://example.com/article"
TEXT = "54,000 veterans are affected."


@dataclass
class Judge:
    """Stands in for `page_leak`: gives one verdict, and keeps the texts it was asked about."""

    reports_estimate: bool

    read: list[str]

    def __call__(self, model: BaseChatModel, bill: str, url: str, text: str) -> Leak:
        """Judge a page."""
        self.read.append(text)
        return Leak(reason="A reason.", reports_estimate=self.reports_estimate)


def guard() -> LeakGuard:
    """A run's guard, with CBO's site blocked and no page yet."""
    model = FakeChatModel(responses=[], requests=[])
    return LeakGuard(BILL, ["cbo.gov"], model)


def test_a_page_the_judge_passes_is_returned_with_its_record(monkeypatch: pytest.MonkeyPatch):
    """Claude gets the tool's answer, the judge read all of it, and the run records the page."""
    judge = Judge(False, [])
    monkeypatch.setattr(module, "page_leak", judge)
    watch = guard()
    fetched = FetchedPage(URL, "Veterans")
    fetch = FakeFetch(TEXT, fetched, [])
    request = sample_tool_call("fetch_page", {"url": URL}, watch)
    answer = withhold_leaks.wrap_tool_call(request, fetch)
    assert answer.content == TEXT
    assert watch.pages == [Page(URL, "Veterans", "fetched")]
    assert judge.read == [TEXT]


def test_a_page_that_reports_the_estimate_is_withheld(monkeypatch: pytest.MonkeyPatch):
    """Claude is told the page is withheld, gets none of its text, and the run records it."""
    judge = Judge(True, [])
    monkeypatch.setattr(module, "page_leak", judge)
    watch = guard()
    fetched = FetchedPage(URL, "Veterans")
    fetch = FakeFetch(TEXT, fetched, [])
    request = sample_tool_call("fetch_page", {"url": URL}, watch)
    answer = withhold_leaks.wrap_tool_call(request, fetch)
    assert answer.content == WITHHELD_TEXT
    assert answer.tool_call_id == "call_1"
    assert answer.artifact is None
    assert watch.pages == [Page(URL, "Veterans", "withheld")]


def test_an_answer_with_no_page_is_returned_unjudged(monkeypatch: pytest.MonkeyPatch):
    """A fetch that failed, like another tool's answer, is Claude's as it is, and the run records none."""
    judge = Judge(True, [])
    monkeypatch.setattr(module, "page_leak", judge)
    watch = guard()
    fetch = FakeFetch("The fetch failed: 404", None, [])
    request = sample_tool_call("fetch_page", {"url": URL}, watch)
    answer = withhold_leaks.wrap_tool_call(request, fetch)
    assert answer.content == "The fetch failed: 404"
    assert watch.pages == []
    assert judge.read == []


def test_a_page_refused_inside_it_is_not_judged(monkeypatch: pytest.MonkeyPatch):
    """With `refuse_blocked_sites` inside it, a page that leads to a blocked site is recorded once, as blocked."""
    judge = Judge(False, [])
    monkeypatch.setattr(module, "page_leak", judge)
    watch = guard()
    fetched = FetchedPage("https://www.cbo.gov/publication/1", "An estimate")
    fetch = FakeFetch(TEXT, fetched, [])
    inside = partial(refuse_blocked_sites.wrap_tool_call, handler=fetch)
    request = sample_tool_call("fetch_page", {"url": URL}, watch)
    answer = withhold_leaks.wrap_tool_call(request, inside)
    assert answer.content == BLOCKED_TEXT
    assert watch.pages == [Page(URL, "", "blocked")]
    assert judge.read == []
