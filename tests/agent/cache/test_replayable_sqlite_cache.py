from pathlib import Path

from langchain_core.globals import set_llm_cache
from langchain_core.language_models import GenericFakeChatModel
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.messages.ai import UsageMetadata

from agent.cache.replayable_sqlite_cache import ReplayableSQLiteCache


def test_second_turn_is_answered_from_the_cache(tmp_path: Path) -> None:
    """A run repeated sends nothing: its second request, which has the first reply in it, is a hit too."""
    path = tmp_path / "responses.db"
    cache = ReplayableSQLiteCache(str(path))
    set_llm_cache(cache)
    usage = UsageMetadata(input_tokens=1, output_tokens=1, total_tokens=2)
    replies = [
        AIMessage("first", usage_metadata=usage),
        AIMessage("second", usage_metadata=usage),
    ]
    # It has two replies to give: a third request sent to it would fail.
    model = GenericFakeChatModel(messages=iter(replies))
    question = HumanMessage("question")
    follow_up = HumanMessage("follow-up")

    for _ in range(2):
        first = model.invoke([question])
        second = model.invoke([question, first, follow_up])
        assert first.content == "first"
        assert second.content == "second"
