import tempfile
from pathlib import Path

from llm.cache.replayable_sqlite_cache import ReplayableSQLiteCache

CACHE_FOLDER = Path(tempfile.gettempdir())
"""The machine's temporary folder."""

CACHE_PATH = CACHE_FOLDER / "formula-harness-responses.db"
"""The file Claude's replies are kept in: a request the same as an earlier one
(model, settings, tools and messages) is answered from it and never sent.
Delete the file for fresh answers."""

response_cache = ReplayableSQLiteCache(str(CACHE_PATH))
"""The cache of Claude's replies, on the file `CACHE_PATH`. Made LangChain's
global cache (`set_llm_cache`), every chat model of the process uses it."""
