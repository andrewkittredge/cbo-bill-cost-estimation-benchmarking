import os

import anthropic

from agent.credentials.federated_credentials import federated_credentials

_client: anthropic.Anthropic | None = None


def client() -> anthropic.Anthropic:
    """Return the shared Anthropic client, creating it on first use.

    On AWS (federation rule set) it signs in with the role's identity; locally
    it uses ANTHROPIC_API_KEY.
    """
    global _client
    if _client is None:
        if "ANTHROPIC_FEDERATION_RULE_ID" in os.environ:
            credentials = federated_credentials()
            _client = anthropic.Anthropic(credentials=credentials)
        else:
            _client = anthropic.Anthropic()
    return _client
