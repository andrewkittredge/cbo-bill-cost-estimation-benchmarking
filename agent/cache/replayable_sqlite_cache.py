from contextlib import suppress

from langchain_community.cache import SQLiteCache
from langchain_core.caches import RETURN_VAL_TYPE
from sqlalchemy.exc import IntegrityError

# What LangChain adds to the usage of a reply it answers from the cache, as it
# is written in a request that has the reply among its messages. The same words
# inside a message's text have their quotes escaped, so they don't match.
CACHE_HIT_COST = ', "total_cost": 0'


class ReplayableSQLiteCache(SQLiteCache):
    """A `SQLiteCache` from which a whole conversation can be answered, not just its first request.

    LangChain marks a reply it takes from the cache with a cost of zero. The
    reply is then sent back as part of the next request, which the mark makes
    different from the one first sent, so a plain `SQLiteCache` never finds
    it. Here the mark is left out of what a request is kept and looked up by.

    Two threads can send the same request at once (the researcher's
    searchers, run in parallel, fetching the same page, whose judge is sent
    the same request): both miss, and the second to keep its reply finds
    the first's already kept. That is not an error: the first's is kept.
    """

    def lookup(self, prompt: str, llm_string: str) -> RETURN_VAL_TYPE | None:
        """Look up the reply to a request.

        Args:
            prompt: The request's messages, as LangChain writes them out.
            llm_string: The model and its settings, likewise.

        Returns:
            The reply, or None if the request was never answered.
        """
        unmarked = prompt.replace(CACHE_HIT_COST, "")
        return super().lookup(unmarked, llm_string)

    def update(self, prompt: str, llm_string: str, return_val: RETURN_VAL_TYPE) -> None:
        """Keep the reply to a request, unless another thread has just kept one to it.

        Args:
            prompt: The request's messages, as LangChain writes them out.
            llm_string: The model and its settings, likewise.
            return_val: The reply.
        """
        unmarked = prompt.replace(CACHE_HIT_COST, "")
        with suppress(IntegrityError):
            super().update(unmarked, llm_string, return_val)
