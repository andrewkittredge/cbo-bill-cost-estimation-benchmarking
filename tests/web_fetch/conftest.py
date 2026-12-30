from collections.abc import Iterator
from pathlib import Path

import pytest
from diskcache import Cache

from web_fetch import fetch_page as tool_module
from web_fetch.page_markdown import page_markdown


@pytest.fixture(autouse=True)
def empty_markdown_cache(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Have the tool keep its pages in a folder of the test's own, empty at first, not in the machine's."""
    cache = Cache(tmp_path / "markdown", eviction_policy="none")
    memoize = cache.memoize()
    memoized = memoize(page_markdown.__wrapped__)
    monkeypatch.setattr(tool_module, "MARKDOWN", cache)
    monkeypatch.setattr(tool_module, "page_markdown", memoized)
    yield
    cache.close()
