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

from agent.models.reply import Reply
from agent.subagents.step_1_reader.reader_sub_agent import reader_sub_agent
from agent.subagents.step_2_researcher.researcher_sub_agent import researcher_sub_agent
from agent.subagents.step_3_analyst.analyst_sub_agent import ANALYST_SUB_AGENT
from agent.subagents.step_4_writer.writer_sub_agent import WRITER_SUB_AGENT
from llm.chat_model import chat_model

# The agent's system prompt.
INSTRUCTIONS_PATH = Path(__file__).with_name("instructions.md")
INSTRUCTIONS = INSTRUCTIONS_PATH.read_text(encoding="utf-8")

# A deep agent comes with a general-purpose subagent, which this one has no
# use for: its work goes to the subagents of the four steps.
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

    It is a deep agent that does none of the work itself: it calls four
    subagents in turn, one for each step by which CBO prepares a cost
    estimate, and hands each the answers of the steps before it. The reader
    understands the legislation, the researcher researches its effects, the
    analyst quantifies them and the writer writes the table. None of them
    can hand work on.

    Args:
        fetch_tool: The tool the reader and the researcher fetch web pages
            with (a `FetchPage` as a tool), their only way to the web: they
            have no search. The analyst and the writer have no way to it.

    Returns:
        The agent, to run with `invoke`. Its answer (the run's
        `structured_response`) is a `Reply`: what it says, and the table,
        copied from the writer's answer.
    """
    reader = reader_sub_agent(fetch_tool)
    researcher = researcher_sub_agent(fetch_tool)
    model = chat_model()
    agent: CompiledStateGraph[Any, Any, Any, Any] = create_deep_agent(
        model=model,
        system_prompt=INSTRUCTIONS,
        response_format=ProviderStrategy(Reply),
        subagents=[reader, researcher, ANALYST_SUB_AGENT, WRITER_SUB_AGENT],
    )
    return agent
