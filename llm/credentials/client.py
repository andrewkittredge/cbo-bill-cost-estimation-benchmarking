import os
from functools import cache

import anthropic

from llm.credentials.federated_credentials import federated_credentials

MAX_RETRIES = 8
"""How many times a request is sent again after a rate limit or another passing
failure. The SDK's own 2 are too few for several eval cases run at once."""


@cache
def client() -> anthropic.Anthropic:
    """Return the shared Anthropic client, creating it on first use.

    On AWS (federation rule set) it signs in with the role's identity; locally
    it uses ANTHROPIC_API_KEY.
    """
    if "ANTHROPIC_FEDERATION_RULE_ID" in os.environ:
        credentials = federated_credentials()
        return anthropic.Anthropic(credentials=credentials, max_retries=MAX_RETRIES)
    return anthropic.Anthropic(max_retries=MAX_RETRIES)
