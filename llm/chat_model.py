from functools import cache

from langchain_anthropic import ChatAnthropic

from llm.credentials.shared_client_chat_anthropic import SharedClientChatAnthropic
from llm.model import BETAS, FALLBACKS


@cache
def chat_model(model_name: str) -> ChatAnthropic:
    """Return the shared chat model of this Claude model, creating it on first use.

    The propose and research calls go through LangChain's `ChatAnthropic`,
    which, when LangSmith tracing is on, records every API request under the
    call's trace as an LLM run with the model that answered and its token
    counts. LangSmith works the cost out from those.

    Args:
        model_name: The id of the Claude model, `MODEL` (in `llm/model.py`)
            or another: "claude-sonnet-5-5", say.

    Returns:
        The chat model: the same one for the same id.
    """
    return SharedClientChatAnthropic(
        model_name=model_name,
        # These three are named as pyright knows them, by the fields' aliases.
        # Thinking counts towards it, and the provisions of a long bill alone
        # can pass 16,000.
        max_tokens_to_sample=64000,
        # The SDK refuses a request for this many tokens that is not streamed.
        streaming=True,
        timeout=None,
        stop=None,
        thinking={"type": "adaptive"},
        output_config={"effort": "medium"},
        betas=BETAS,
        # `fallbacks` isn't a ChatAnthropic field; model_kwargs passes it
        # through to the request as it is.
        model_kwargs={"fallbacks": FALLBACKS},
    )
