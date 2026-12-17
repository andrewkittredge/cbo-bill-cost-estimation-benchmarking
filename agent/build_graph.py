import tempfile
from pathlib import Path
from typing import Any

from deepagents import (
    GeneralPurposeSubagentProfile,
    HarnessProfile,
    register_harness_profile,
)
from langchain_core.globals import set_llm_cache
from langchain_core.tools import BaseTool
from langgraph.graph import START, StateGraph  # pyright: ignore[reportMissingTypeStubs]
from langgraph.graph.state import CompiledStateGraph  # pyright: ignore[reportMissingTypeStubs]

from agent.cache.replayable_sqlite_cache import ReplayableSQLiteCache
from agent.models.estimate_state import EstimateState
from agent.subagents.run_sub_agent import RunSubAgent
from agent.subagents.step_1_reader.reader_sub_agent import reader_sub_agent
from agent.subagents.step_2_researcher.researcher.researcher_sub_agent import (
    researcher_sub_agent,
)
from agent.subagents.step_3_analyst.analyst_sub_agent import analyst_sub_agent
from agent.subagents.step_4_writer.writer_sub_agent import writer_sub_agent
from llm.chat_model import chat_model

# A deep agent comes with a general-purpose subagent, which it hands work to
# through a `task` tool. The subagents of the four steps do not get it: each
# does its own step. Only the researcher has a `task` tool, to hand its web
# searches to its own subagent, the searcher, and the searcher, to hand each
# page it wants read to its own, the page reader.
no_general_purpose = GeneralPurposeSubagentProfile(enabled=False)
profile = HarnessProfile(general_purpose_subagent=no_general_purpose)
register_harness_profile("anthropic", profile)

# Claude's replies are kept in this file, in the machine's temporary folder:
# a request the same as an earlier one (model, settings, tools and messages)
# is answered from it and never sent. It is LangChain's global cache, so
# every chat model of the process uses it. Delete the file for fresh answers.
CACHE_FOLDER = Path(tempfile.gettempdir())
CACHE_PATH = CACHE_FOLDER / "formula-harness-responses.db"
cache = ReplayableSQLiteCache(str(CACHE_PATH))
set_llm_cache(cache)


def build_graph(
    model_name: str,
    searcher_model_name: str,
    fetch_tool: BaseTool,
    search_tool: dict[str, Any],
) -> CompiledStateGraph[EstimateState, None, EstimateState, EstimateState]:
    """The graph that predicts the At a Glance table of CBO's cost estimate of a bill.

    Four nodes in a row, one for each step by which CBO prepares a cost
    estimate, and no model over them: the order is fixed here. Each node
    runs its step's subagent, a deep agent of its own, on the bill's name and
    version and the answers of the steps before it that it needs, and keeps the answer
    in the graph's state (see `RunSubAgent`). The reader understands the
    legislation; the researcher, sent the legislation, researches its
    effects; the analyst, sent the legislation and the research, quantifies
    them; the writer, sent the legislation and the effects, writes the
    table. Only the researcher hands work on: its web searches, to its own
    subagent, the searcher, which hands each page it wants read to its own,
    the page reader.

    Args:
        model_name: The id of the Claude model the four subagents use.
        searcher_model_name: The id of the Claude model the searcher and its
            page reader use: the same as model_name, or a cheaper one.
        fetch_tool: The tool the reader, the researcher and the page reader
            fetch web pages with (a `FetchPage` as a tool), the reader's and
            the researcher's only way to the web. The analyst and the writer
            have no way to it.
        search_tool: The tool the searcher searches the web with: the
            definition of the API's web search, which Anthropic's servers
            run. No other subagent has it.

    Returns:
        The graph, to run with `invoke` on an `EstimateState` that has the
        bill, its version and its text. The run ends with every answer in its
        state: the table is its `glance`, the writer's answer.
    """
    model = chat_model(model_name)
    searcher_model = chat_model(searcher_model_name)
    reader = reader_sub_agent(model, fetch_tool)
    researcher = researcher_sub_agent(model, searcher_model, fetch_tool, search_tool)
    analyst = analyst_sub_agent(model)
    writer = writer_sub_agent(model)
    reads = RunSubAgent(reader, [], "legislation")
    researches = RunSubAgent(researcher, ["legislation"], "research")
    quantifies = RunSubAgent(analyst, ["legislation", "research"], "effects")
    writes = RunSubAgent(writer, ["legislation", "effects"], "glance")
    steps = [
        ("reader", reads),
        ("researcher", researches),
        ("analyst", quantifies),
        ("writer", writes),
    ]
    graph = StateGraph(EstimateState)
    graph.add_sequence(steps)
    graph.add_edge(START, "reader")
    return graph.compile()  # pyright: ignore[reportUnknownMemberType]
