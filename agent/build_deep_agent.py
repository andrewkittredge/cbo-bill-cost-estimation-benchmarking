import tempfile
from pathlib import Path
from typing import Any

from deepagents import (
    GeneralPurposeSubagentProfile,
    HarnessProfile,
    create_deep_agent,  # pyright: ignore[reportUnknownVariableType]
    register_harness_profile,
)
from langchain.agents.structured_output import ProviderStrategy
from langchain_community.cache import SQLiteCache
from langchain_core.globals import set_llm_cache
from langchain_core.tools import BaseTool
from langgraph.graph.state import CompiledStateGraph  # pyright: ignore[reportMissingTypeStubs]

from agent.llm.chat_model import chat_model
from agent.models.reply import Reply
from agent.subagents.estimator.estimator_sub_agent import estimator_sub_agent

# The agent's system prompt.
INSTRUCTIONS_PATH = Path(__file__).with_name("instructions.md")
INSTRUCTIONS = INSTRUCTIONS_PATH.read_text(encoding="utf-8")

# A deep agent comes with a general-purpose subagent, which this one has no
# use for: its work goes to the estimator.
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
    fetch_tool: BaseTool,
) -> CompiledStateGraph[Any, Any, Any, Any]:
    """The agent that predicts the At a Glance table of CBO's cost estimate of a bill.

    It is a deep agent that does none of the work itself: it hands the
    request to the `estimator` subagent, which cannot hand work on.

    Args:
        fetch_tool: The tool the subagent fetches web pages with (a
            `FetchPage` as a tool), its only way to the web: it has no search.

    Returns:
        The agent, to run with `invoke`. Its answer (the run's
        `structured_response`) is a `Reply`: what it says, and the table,
        copied from its subagent's answer.
    """
    bill_estimator = estimator_sub_agent(fetch_tool)
    model = chat_model()
    agent: CompiledStateGraph[Any, Any, Any, Any] = create_deep_agent(
        model=model,
        system_prompt=INSTRUCTIONS,
        response_format=ProviderStrategy(Reply),
        subagents=[bill_estimator],
    )
    return agent
