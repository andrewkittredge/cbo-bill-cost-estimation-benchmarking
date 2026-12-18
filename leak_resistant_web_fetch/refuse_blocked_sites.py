import logging
from collections.abc import Callable
from typing import Any

from langchain.agents.middleware import ToolCallRequest, wrap_tool_call
from langchain_core.messages import ToolMessage
from langgraph.types import Command

from leak_resistant_web_fetch.block_url import block_url
from leak_resistant_web_fetch.leak_guard import LeakGuard
from leak_resistant_web_fetch.page import Page
from web_fetch.fetched_page import FetchedPage

log = logging.getLogger(__name__)

BLOCKED_TEXT = "This page is blocked. Use other sources."


@wrap_tool_call
def refuse_blocked_sites(
    request: ToolCallRequest,
    handler: Callable[[ToolCallRequest], ToolMessage | Command[Any]],
) -> ToolMessage | Command[Any]:
    """Keeps an agent from fetching a page of a blocked site.

    Middleware for an agent that has the `fetch_page` tool, in a run whose
    context is a `LeakGuard`. A URL on one of the guard's blocked sites is not
    requested (see `block_url`), and a page a request led to on one is
    refused: a fetch is known by its answer, which has a `FetchedPage` with
    it. Either is added to the guard's `pages`, of kind 'blocked'. Any other
    call is passed on, and its answer returned as it is.

    Listed after `withhold_leaks`, so that it is inside it: the judge is then
    not asked about a page refused here.

    Args:
        request: A tool call of the agent's, with the run's context.
        handler: Runs the tool, and returns its answer.

    Returns:
        What Claude is told: the tool's answer, or that the page is blocked.
    """
    # LangChain types a tool call's context as None: a run's is its caller's.
    guard: LeakGuard = request.runtime.context  # pyright: ignore[reportUnknownMemberType, reportAssignmentType]
    call = request.tool_call
    # A call without a URL has none to block: another tool's, or one the
    # fetch tool answers with an error.
    asked = call["args"].get("url", "")
    url = str(asked)
    if block_url(url, guard.blocked_domains):
        log.info("fetch blocked: %s", url)
        blocked = Page(url, "", "blocked")
        guard.pages.append(blocked)
        return ToolMessage(BLOCKED_TEXT, tool_call_id=call["id"], name=call["name"])
    result = handler(request)
    if not isinstance(result, ToolMessage):
        return result
    fetched = result.artifact
    if not isinstance(fetched, FetchedPage):
        return result
    if block_url(fetched.url, guard.blocked_domains):
        log.info("fetch blocked: %s, which led to %s", url, fetched.url)
        blocked = Page(url, "", "blocked")
        guard.pages.append(blocked)
        return ToolMessage(BLOCKED_TEXT, tool_call_id=call["id"], name=call["name"])
    return result
