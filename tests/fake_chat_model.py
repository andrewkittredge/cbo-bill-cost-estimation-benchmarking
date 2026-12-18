from collections.abc import Sequence
from typing import Any

from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import BaseMessage
from langchain_core.outputs import ChatResult


class FakeChatModel(FakeMessagesListChatModel):
    """Stands in for Claude: answers with its `responses` in turn, and keeps what it was sent."""

    requests: list[list[BaseMessage]]
    """The messages of each request, in the order the requests were made."""

    def bind_tools(self, tools: Sequence[Any], **kwargs: Any) -> "FakeChatModel":
        """Take the agent's tools and response format, which a fake has no use for."""
        return self

    def _generate(self, messages: list[BaseMessage], *args: Any, **kwargs: Any) -> ChatResult:
        self.requests.append(messages)
        return super()._generate(messages, *args, **kwargs)
