import pytest
from langchain_core.globals import set_llm_cache


@pytest.fixture(autouse=True)
def no_response_cache() -> None:
    """Send every request: `agent/build_deep_agent.py` turns on a cache of replies when imported."""
    set_llm_cache(None)
