import logging

import requests
from langchain.agents.middleware import ToolCallRequest
from markitdown import MarkItDownException

log = logging.getLogger(__name__)


def fetch_failure(error: Exception, request: ToolCallRequest) -> str | None:
    """Say why a fetch failed, for Claude to be told.

    The `on_error` of LangChain's `ToolErrorMiddleware`, for an agent that has
    the `fetch_page` tool: the middleware answers the call with these words,
    as a tool message marked an error, and the agent's run goes on.

    Args:
        error: What the call of the tool raised.
        request: The call.

    Returns:
        What Claude is told of a failed fetch. None for any other error,
        which the middleware then raises again.
    """
    match error:
        case requests.RequestException():
            told = f"The fetch failed: {error}"
        case MarkItDownException():
            told = f"The page could not be read: {error}"
        case _:
            return None
    url = request.tool_call["args"].get("url", "")
    log.info("fetch failed: %s: %s", url, error)
    return told
