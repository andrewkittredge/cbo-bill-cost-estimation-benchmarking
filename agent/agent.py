import tempfile
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from deepagents import (
    FilesystemMiddleware,
    GeneralPurposeSubagentProfile,
    HarnessProfile,
    create_deep_agent,  # pyright: ignore[reportUnknownVariableType]
    register_harness_profile,
)
from langchain.agents import create_agent  # pyright: ignore[reportUnknownVariableType]
from langchain.agents.middleware import AgentMiddleware, ModelCallLimitMiddleware
from langchain.agents.structured_output import ProviderStrategy
from langchain_anthropic.middleware import AnthropicPromptCachingMiddleware
from langchain_community.cache import SQLiteCache
from langchain_core.globals import set_llm_cache
from langchain_core.runnables import Runnable
from langchain_core.tools import BaseTool
from pydantic import BaseModel

from agent.chat_model import chat_model
from agent.models.reply import Reply
from agent.resume_paused_turn import ResumePausedTurn
from agent.subagents.modeler.modeler import modeler
from agent.subagents.researcher.researcher import researcher

# The agent's system prompt.
INSTRUCTIONS_PATH = Path(__file__).with_name("instructions.md")
INSTRUCTIONS = INSTRUCTIONS_PATH.read_text(encoding="utf-8")

# How many API requests the agent itself may make: one to have the model
# built, one to have its variables researched, one to answer, and some to spare.
REQUESTS = 6

# A deep agent comes with a general-purpose subagent, which this one has no
# use for: its work goes to the modeler and the researcher.
no_general_purpose = GeneralPurposeSubagentProfile(enabled=False)
profile = HarnessProfile(general_purpose_subagent=no_general_purpose)
register_harness_profile("anthropic", profile)

# Claude's replies are kept in this file, in the machine's temporary folder:
# a request the same as an earlier one (model, settings, tools and messages)
# is answered from it and never sent. It is LangChain's global cache, so
# every chat model of the process uses it. Delete the file for fresh answers.
CACHE_FOLDER = Path(tempfile.gettempdir())
CACHE_PATH = CACHE_FOLDER / "formula-harness-responses.db"
cache = SQLiteCache(str(CACHE_PATH))
set_llm_cache(cache)


def build_deep_agent(
    blocked_domains: Sequence[str] = (), fetch_tool: BaseTool | None = None
) -> Runnable[Any, Any]:
    """The agent that answers a question with a model whose variables have values.

    It is a deep agent that does none of the work itself. It has the
    `modeler` subagent build the model, then hands each of the model's
    variables to a `researcher` subagent, all at the same time. Subagents
    cannot hand work on.

    Args:
        blocked_domains: Sites the subagents may neither search nor fetch
            (see `search_tools`). Empty: none.
        fetch_tool: A tool the subagents fetch pages with in place of the
            API's (see `search_tools`). None: the API's.

    Returns:
        The agent, to run with `run_agent`. Its answer is a `Reply`;
        the model and the records are its subagents' answers, which
        `task_answers` reads from the run's messages.
    """
    model_builder = modeler(blocked_domains, fetch_tool)
    term_researcher = researcher(blocked_domains, fetch_tool)
    limit = ModelCallLimitMiddleware(run_limit=REQUESTS)
    resume = ResumePausedTurn()
    # The agent's files are kept in the run's state, never on disk; reading
    # one is the only file tool a deep agent cannot go without.
    files = FilesystemMiddleware(tools=["read_file"])
    return create_deep_agent(
        model=chat_model(),
        system_prompt=INSTRUCTIONS,
        response_format=ProviderStrategy(Reply),
        subagents=[model_builder, term_researcher],
        middleware=[limit, resume, files],
    )


def plain_agent(
    instructions: str, tools: Sequence[Any], form: type[BaseModel], requests: int
) -> Runnable[Any, Any]:
    """An agent with no subagents: each of the CBO eval's two judges is one.

    Its requests use the API's prompt caching, which the deep agent's get
    from `deepagents`: each reads what the one before it sent (tools, system
    prompt, the turns so far) at a fraction of the input price.

    Args:
        instructions: Its system prompt.
        tools: The tools it may use: ones the API runs, as dicts (see
            `search_tools`), or the caller's own.
        form: The form of its answer.
        requests: How many API requests it may make, not counting resumed
            ones.

    Returns:
        The agent, to run with `run_agent` or `invoke`. Its answer, a
        `form`, is the run's `structured_response`.
    """
    limit = ModelCallLimitMiddleware(run_limit=requests)
    resume = ResumePausedTurn()
    caching = AnthropicPromptCachingMiddleware()
    middleware: list[AgentMiddleware[Any, Any, Any]] = [limit, resume, caching]
    model = chat_model()
    built: Runnable[Any, Any] = create_agent(
        model,
        tools,
        system_prompt=instructions,
        response_format=ProviderStrategy(form),
        middleware=middleware,
    )
    return built
