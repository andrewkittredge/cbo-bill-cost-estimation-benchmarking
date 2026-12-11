from langchain_core.messages import AIMessage

from agent.llm.llm_error import LLMError


def check_stop(reply: AIMessage) -> None:
    """Reject a reply that Claude did not finish.

    Args:
        reply: The message Claude returned.

    Raises:
        LLMError: If Claude refused or ran out of tokens.
    """
    stop_reason = reply.response_metadata.get("stop_reason")
    if stop_reason == "refusal":
        raise LLMError("Claude declined this request.")
    if stop_reason == "max_tokens":
        raise LLMError("Claude's answer was cut off; try again.")
