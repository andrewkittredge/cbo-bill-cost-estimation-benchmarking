from langchain_anthropic import ChatAnthropic

from agent.credentials.shared_client_chat_anthropic import SharedClientChatAnthropic
from agent.model import BETAS, FALLBACKS, MODEL

_chat_model: ChatAnthropic | None = None


def chat_model() -> ChatAnthropic:
    """Return the shared chat model, creating it on first use.

    The propose and research calls go through LangChain's `ChatAnthropic`,
    which, when LangSmith tracing is on, records every API request under the
    call's trace as an LLM run with the model that answered and its token
    counts. LangSmith works the cost out from those.
    """
    global _chat_model
    if _chat_model is None:
        _chat_model = SharedClientChatAnthropic(
            model_name=MODEL,
            # These three are named as pyright knows them, by the fields' aliases.
            max_tokens_to_sample=16000,
            timeout=None,
            stop=None,
            thinking={"type": "adaptive"},
            output_config={"effort": "medium"},
            betas=BETAS,
            # `fallbacks` isn't a ChatAnthropic field; model_kwargs passes it
            # through to the request as it is.
            model_kwargs={"fallbacks": FALLBACKS},
        )
    return _chat_model
