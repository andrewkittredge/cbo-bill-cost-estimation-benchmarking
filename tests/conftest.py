import pytest
from langchain_core.globals import set_llm_cache

import server.store.load
import server.store.recent
import server.store.save
from tests.fake_context import FakeContext
from tests.fake_table import FakeTable


@pytest.fixture
def table(monkeypatch: pytest.MonkeyPatch) -> FakeTable:
    """Replace the DynamoDB table with one in memory, and hand it to the test."""
    fake = FakeTable()
    for module in (server.store.load, server.store.recent, server.store.save):
        monkeypatch.setattr(module, "table", fake)
    return fake


@pytest.fixture
def ctx() -> FakeContext:
    """The request a tool is called with, as the deployed app sees it."""
    return FakeContext({"host": "app.example.com", "x-forwarded-proto": "https"})


@pytest.fixture(autouse=True)
def no_response_cache() -> None:
    """Send every request: `agent/agent.py` turns on a cache of replies when imported."""
    set_llm_cache(None)
