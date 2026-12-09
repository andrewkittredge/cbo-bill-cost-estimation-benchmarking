from langchain_anthropic import ChatAnthropic
from langgraph.constants import TAG_NOSTREAM

from agent.credentials.shared_client_chat_anthropic import SharedClientChatAnthropic

# The model that reads every page fetched: the small one, since there is one
# call per page and the question put to it is simple.
JUDGE_MODEL = "claude-haiku-5-5"


def judge_model() -> ChatAnthropic:
    """The chat model that judges whether a fetched page gives the answer away.

    Its replies are kept out of the agent's stream (the tag), which would
    otherwise take them for the replies of the subagent that fetched the page.
    """
    return SharedClientChatAnthropic(
        model_name=JUDGE_MODEL,
        # These three are named as pyright knows them, by the fields' aliases.
        max_tokens_to_sample=1000,
        timeout=None,
        stop=None,
        tags=[TAG_NOSTREAM],
    )
