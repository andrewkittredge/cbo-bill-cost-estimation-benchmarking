import sqlite3
from pathlib import Path
from typing import Any

import pytest
from langchain_community.cache import SQLiteCache
from langchain_core.globals import set_llm_cache
from langchain_core.language_models import GenericFakeChatModel
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.messages.ai import UsageMetadata
from langchain_core.outputs import Generation
from sqlalchemy.exc import IntegrityError

from agent.cache.replayable_sqlite_cache import ReplayableSQLiteCache


def kept_by_another_thread(*args: Any) -> None:
    """Stands in for `SQLiteCache.update` when another thread has just kept a reply to the same request."""
    unique = sqlite3.IntegrityError("UNIQUE constraint failed: full_llm_cache.prompt")
    raise IntegrityError("INSERT INTO full_llm_cache", None, unique)


def test_a_reply_kept_at_once_by_another_thread_is_not_an_error(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Two threads that send the same request at once both keep the reply: the second finds the first's, and goes on."""
    path = tmp_path / "responses.db"
    cache = ReplayableSQLiteCache(str(path))
    monkeypatch.setattr(SQLiteCache, "update", kept_by_another_thread)
    reply = Generation(text="reply")
    cache.update("request", "model", [reply])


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
