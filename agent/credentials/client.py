import os
from functools import cache

import anthropic

from agent.credentials.federated_credentials import federated_credentials


@cache
def client() -> anthropic.Anthropic:
    """Return the shared Anthropic client, creating it on first use.

    On AWS (federation rule set) it signs in with the role's identity; locally
    it uses ANTHROPIC_API_KEY.
    """
    if "ANTHROPIC_FEDERATION_RULE_ID" in os.environ:
        credentials = federated_credentials()
        return anthropic.Anthropic(credentials=credentials)
    return anthropic.Anthropic()
