import tempfile
from collections.abc import Sequence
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
from langchain_core.runnables import Runnable
from langchain_core.tools import BaseTool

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
    blocked_domains: Sequence[str] = (), fetch_tool: BaseTool | None = None
) -> Runnable[Any, Any]:
    """The agent that predicts the At a Glance table of CBO's cost estimate of a bill.

    It is a deep agent that does none of the work itself: it hands the
    request to the `estimator` subagent, which cannot hand work on.

    Args:
        blocked_domains: Sites the subagent may neither search nor fetch
            (see `search_tools`). Empty: none.
        fetch_tool: A tool the subagent fetches pages with in place of the
            API's (see `search_tools`). None: the API's.

    Returns:
        The agent, to run with `invoke`. Its answer is a `Reply`;
        the table is its subagent's answer, which `subagent_answers`
        reads from the run's messages.
    """
    bill_estimator = estimator_sub_agent(blocked_domains, fetch_tool)
    return create_deep_agent(  # pyright: ignore[reportUnknownVariableType]
        model=chat_model(),
        system_prompt=INSTRUCTIONS,
        response_format=ProviderStrategy(Reply),
        subagents=[bill_estimator],
    )
