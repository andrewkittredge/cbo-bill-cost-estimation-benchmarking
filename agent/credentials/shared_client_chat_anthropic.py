from functools import cached_property

import anthropic
from langchain_anthropic import ChatAnthropic

from agent.credentials.client import client


class SharedClientChatAnthropic(ChatAnthropic):
    """LangChain's `ChatAnthropic` on the app's own SDK client (`client()`).

    `ChatAnthropic` builds its client with `api_key=""` when
    ANTHROPIC_API_KEY is unset, and the SDK takes even an empty key as a
    credential, which switches off the workload identity federation the
    deployed app signs in with. Reusing the shared client keeps one way of
    signing in, local or deployed.
    """

    @cached_property
    def _client(self) -> anthropic.Client:
        return client()
