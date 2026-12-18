from leak_resistant_web_fetch.leak_guard import LeakGuard
from leak_resistant_web_fetch.page import Page
from leak_resistant_web_fetch.refuse_blocked_sites import (
    BLOCKED_TEXT,
    refuse_blocked_sites,
)
from tests.fake_chat_model import FakeChatModel
from tests.fake_fetch import FakeFetch
from tests.sample_tool_call import sample_tool_call
from web_fetch.fetched_page import FetchedPage

URL = "https://example.com/article"
BLOCKED_URL = "https://www.cbo.gov/publication/1"
TEXT = "54,000 veterans are affected."


def guard() -> LeakGuard:
    """A run's guard, with CBO's site blocked and no page yet."""
    judge = FakeChatModel(responses=[], requests=[])
    return LeakGuard("H.R. 1, Sample Act", ["cbo.gov"], judge)


def test_a_blocked_site_is_not_requested():
    """CBO's own pages are refused before the tool is run, and the run records it."""
    watch = guard()
    fetched = FetchedPage(BLOCKED_URL, "An estimate")
    fetch = FakeFetch(TEXT, fetched, [])
    request = sample_tool_call("fetch_page", {"url": BLOCKED_URL}, watch)
    answer = refuse_blocked_sites.wrap_tool_call(request, fetch)
    assert answer.content == BLOCKED_TEXT
    assert answer.tool_call_id == "call_1"
    assert watch.pages == [Page(BLOCKED_URL, "", "blocked")]
    assert fetch.asked == []


def test_a_page_that_leads_to_a_blocked_site_is_blocked():
    """A redirect does not get round the block."""
    watch = guard()
    fetched = FetchedPage(BLOCKED_URL, "An estimate")
    fetch = FakeFetch(TEXT, fetched, [])
    request = sample_tool_call("fetch_page", {"url": URL}, watch)
    answer = refuse_blocked_sites.wrap_tool_call(request, fetch)
    assert answer.content == BLOCKED_TEXT
    assert watch.pages == [Page(URL, "", "blocked")]


def test_a_page_of_another_site_is_passed_on():
    """Claude gets the tool's answer, and nothing is recorded: that is left to `withhold_leaks`."""
    watch = guard()
    fetched = FetchedPage(URL, "Veterans")
    fetch = FakeFetch(TEXT, fetched, [])
    request = sample_tool_call("fetch_page", {"url": URL}, watch)
    answer = refuse_blocked_sites.wrap_tool_call(request, fetch)
    assert answer.content == TEXT
    assert answer.artifact == fetched
    assert watch.pages == []


def test_a_failed_fetch_is_passed_on():
    """Why it failed is the tool's answer, and there is no page to refuse."""
    watch = guard()
    fetch = FakeFetch("The fetch failed: 404", None, [])
    request = sample_tool_call("fetch_page", {"url": URL}, watch)
    answer = refuse_blocked_sites.wrap_tool_call(request, fetch)
    assert answer.content == "The fetch failed: 404"
    assert watch.pages == []


def test_another_tool_s_call_is_passed_on():
    """A call without a URL is run, and its answer returned as it is."""
    watch = guard()
    fetch = FakeFetch("A BILL", None, [])
    request = sample_tool_call("read_file", {"file_path": "/bill.md"}, watch)
    answer = refuse_blocked_sites.wrap_tool_call(request, fetch)
    assert answer.content == "A BILL"
    assert fetch.asked == [{"file_path": "/bill.md"}]
    assert watch.pages == []
