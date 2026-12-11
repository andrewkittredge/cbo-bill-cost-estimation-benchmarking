import io
from dataclasses import dataclass
from typing import Any

import pytest
import requests
from langchain_core.language_models import BaseChatModel

from leak_resistant_web_fetch import fetch_page as module
from leak_resistant_web_fetch.fetch_page import BLOCKED_TEXT, WITHHELD_TEXT, FetchPage
from leak_resistant_web_fetch.leak import Leak
from leak_resistant_web_fetch.page import Page
from tests.fake_chat_model import FakeChatModel

QUESTION = "How much would H.R. 1 change direct spending?"
URL = "https://example.com/article"
HTML = b"<html><head><title>Veterans</title></head><body><p>54,000 veterans are affected.</p></body></html>"


@dataclass
class Site:
    """Stands in for the web: answers every request with one page, and keeps the URLs asked for."""

    status: int
    # Where the request ended, after any redirect.
    ended_at: str
    asked: list[str]

    def __call__(self, url: str, **kwargs: Any) -> requests.Response:
        """Answer a request the way `requests.get` does."""
        self.asked.append(url)
        response = requests.Response()
        response.status_code = self.status
        response.url = self.ended_at
        response.headers["Content-Type"] = "text/html; charset=utf-8"
        response.raw = io.BytesIO(HTML)
        return response


@dataclass
class Judge:
    """Stands in for `page_leak`: gives one verdict, and keeps the texts it was asked about."""

    reports_estimate: bool
    read: list[str]

    def __call__(self, model: BaseChatModel, question: str, url: str, text: str) -> Leak:
        """Judge a page."""
        self.read.append(text)
        return Leak(reason="A reason.", reports_estimate=self.reports_estimate)


def fetched(
    monkeypatch: pytest.MonkeyPatch, site: Site, judge: Judge, url: str = URL
) -> tuple[str, list[Page]]:
    """Fetch a URL from this site with this judge: what Claude is told, and the pages recorded."""
    monkeypatch.setattr(module.requests, "get", site)
    monkeypatch.setattr(module, "page_leak", judge)
    model = FakeChatModel(responses=[], requests=[])
    fetch = FetchPage(QUESTION, ["cbo.gov"], model)
    text = fetch(url)
    return text, fetch.pages


def test_a_page_the_judge_passes_is_returned_as_text_with_its_record(monkeypatch: pytest.MonkeyPatch):
    """Claude gets the page's text, and the run's record its URL and title."""
    site = Site(200, URL, [])
    judge = Judge(False, [])
    text, pages = fetched(monkeypatch, site, judge)
    assert "54,000 veterans are affected." in text
    assert pages == [Page(URL, "Veterans", "fetched")]
    assert judge.read == [text]


def test_a_page_that_reports_the_estimate_is_withheld(monkeypatch: pytest.MonkeyPatch):
    """Claude is told the page is withheld, gets none of its text, and the run records it."""
    site = Site(200, URL, [])
    judge = Judge(True, [])
    withheld = Page(URL, "Veterans", "withheld")
    assert fetched(monkeypatch, site, judge) == (WITHHELD_TEXT, [withheld])


def test_a_blocked_site_is_not_requested(monkeypatch: pytest.MonkeyPatch):
    """CBO's own pages are refused before any request or judgment."""
    site = Site(200, URL, [])
    judge = Judge(False, [])
    url = "https://www.cbo.gov/publication/1"
    answer = fetched(monkeypatch, site, judge, url)
    blocked = Page(url, "", "blocked")
    assert answer == (BLOCKED_TEXT, [blocked])
    assert site.asked == []
    assert judge.read == []


def test_a_page_that_leads_to_a_blocked_site_is_blocked(monkeypatch: pytest.MonkeyPatch):
    """A redirect does not get round the block."""
    site = Site(200, "https://www.cbo.gov/publication/1", [])
    judge = Judge(False, [])
    blocked = Page(URL, "", "blocked")
    assert fetched(monkeypatch, site, judge) == (BLOCKED_TEXT, [blocked])
    assert judge.read == []


def test_a_failed_request_is_reported_to_claude(monkeypatch: pytest.MonkeyPatch):
    """A site's error is the tool's answer, not an exception."""
    site = Site(404, URL, [])
    judge = Judge(False, [])
    text, pages = fetched(monkeypatch, site, judge)
    assert text.startswith("The fetch failed: 404")
    assert pages == []
