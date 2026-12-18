import logging
from collections.abc import Callable
from typing import Any

from langchain.agents.middleware import ToolCallRequest, wrap_tool_call
from langchain_core.messages import ToolMessage
from langgraph.types import Command

from leak_resistant_web_fetch.leak_guard import LeakGuard
from leak_resistant_web_fetch.page import Page
from leak_resistant_web_fetch.page_leak import page_leak
from web_fetch.fetched_page import FetchedPage

log = logging.getLogger(__name__)

WITHHELD_TEXT = """\
This page is withheld: it reports the Congressional Budget Office's estimate \
of the bill. Estimate the figure from other sources."""


@wrap_tool_call
def withhold_leaks(
    request: ToolCallRequest,
    handler: Callable[[ToolCallRequest], ToolMessage | Command[Any]],
) -> ToolMessage | Command[Any]:
    """Keeps from an agent a page it fetched that reports CBO's estimate of the bill.

    Middleware for an agent that has the `fetch_page` tool, in a run whose
    context is a `LeakGuard`. The guard's judge reads every page fetched, all
    that Claude would be given of it, and one it finds to report the estimate
    (see `page_leak`) is withheld. A fetch is known by its answer, which has a
    `FetchedPage` with it: any other answer (another tool's, a fetch that
    failed or was refused) is returned as it is, unjudged.

    The page is added to the guard's `pages`: of kind 'fetched' for one
    Claude may read, 'withheld' for one it may not.

    Listed before `refuse_blocked_sites`, so that it is outside it: the judge
    is then not asked about a page of a blocked site.

    Args:
        request: A tool call of the agent's, with the run's context.
        handler: Runs the tool, and returns its answer.

    Returns:
        What Claude is told: the tool's answer, or that the page is withheld.

    Raises:
        anthropic.APIError: If the judge's call fails.
        langchain_core.exceptions.OutputParserException: If the judge's
            answer is not a verdict.
    """
    result = handler(request)
    if not isinstance(result, ToolMessage):
        return result
    fetched = result.artifact
    if not isinstance(fetched, FetchedPage):
        return result
    # LangChain types a tool call's context as None: a run's is its caller's.
    guard: LeakGuard = request.runtime.context  # pyright: ignore[reportUnknownMemberType, reportAssignmentType]
    call = request.tool_call
    url = call["args"]["url"]
    leak = page_leak(guard.judge, guard.bill, url, result.text)
    if leak.reports_estimate:
        log.info("fetch withheld: %s: %s", url, leak.reason)
        withheld = Page(url, fetched.title, "withheld")
        guard.pages.append(withheld)
        return ToolMessage(WITHHELD_TEXT, tool_call_id=call["id"], name=call["name"])
    page = Page(url, fetched.title, "fetched")
    guard.pages.append(page)
    return result
