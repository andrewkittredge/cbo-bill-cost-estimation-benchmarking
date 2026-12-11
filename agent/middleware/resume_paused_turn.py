from collections.abc import Callable
from typing import Any

from langchain.agents.middleware import AgentMiddleware, ModelRequest, ModelResponse
from langchain.agents.structured_output import StructuredOutputValidationError

from agent.llm.llm_error import LLMError
from agent.middleware.check_stop import check_stop

# How many times one turn may be resumed.
RESUMES = 8


class ResumePausedTurn(AgentMiddleware[Any, Any, Any]):
    """Carry on a reply the API paused, and reject one Claude did not finish.

    A reply stops with `pause_turn` while a server-side search or fetch is
    still running. The agent takes a reply with no tool calls as the final
    answer and fails to read it as one; this sends the paused reply back so
    Claude resumes it. A reply that fails for another reason (Claude declined,
    or ran out of tokens) becomes an LLMError.
    """

    def wrap_model_call(
        self,
        request: ModelRequest[Any],
        handler: Callable[[ModelRequest[Any]], ModelResponse[Any]],
    ) -> ModelResponse[Any]:
        """Make the request, again with the reply so far while it comes back paused.

        Raises:
            LLMError: If Claude declined, the answer was cut off or does not
                fit the answer's form, or the turn is still paused after
                RESUMES resumptions.
        """
        for _ in range(RESUMES):
            try:
                return handler(request)
            except StructuredOutputValidationError as error:
                reply = error.ai_message
            check_stop(reply)
            if reply.response_metadata.get("stop_reason") != "pause_turn":
                raise LLMError("Claude's answer did not have the expected form.")
            messages = [*request.messages, reply]
            request = request.override(messages=messages)
        raise LLMError("Claude did not finish its searches.")
