from collections.abc import Callable
from typing import Any

from langchain.agents.middleware import AgentMiddleware, ModelRequest, ModelResponse
from langchain_core.exceptions import ModelRefusalError
from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.runnables.config import ContextThreadPoolExecutor
from langchain_text_splitters import RecursiveCharacterTextSplitter

from agent.models.page_answer import PageAnswer

# The longest page read whole, and the length of the parts a longer one is
# read in, in characters. Claude Haiku's price per token is five times higher
# for a prompt of more than 100,000 tokens. The densest pages (tables of
# figures) have some 1.7 characters to a token, so a part is at most some
# 88,000, which leaves room for the instructions.
PART_CHARS = 150_000

# How much of a part the next one repeats, so that a table or a paragraph cut
# at the end of one is in the other with what comes before it.
OVERLAP_CHARS = 10_000

SPLITTER = RecursiveCharacterTextSplitter(chunk_size=PART_CHARS, chunk_overlap=OVERLAP_CHARS)

# What stands in a request for a long page other than the one it has a part of.
READ_APART = "This page is read apart from this one."

# Has Claude answer from the part it is given, not fetch again. It goes in the
# model's settings: LangChain leaves a request's own `tool_choice` out when
# the answer has a form (`ProviderStrategy`).
NO_TOOL = {"type": "none"}


class ReadInParts(AgentMiddleware[Any, None, Any]):
    """Has the page reader read a long page in parts, one request for each.

    Each request is the conversation so far with one part in the page's
    place, so no request holds two parts, and they are sent side by side.
    Their answers are joined here, by no model: every passage is kept, in
    the order of the page. A part Claude declines to read is left out, and
    the answer says so: the garbled text of a table in a PDF can be taken
    for something it is not, and the rest of the page is still of use. A
    page no longer than a part is read whole.
    """

    def wrap_model_call(
        self,
        request: ModelRequest[None],
        handler: Callable[[ModelRequest[None]], ModelResponse[Any]],
    ) -> ModelResponse[Any]:
        """Send a request once or, when it holds a long page, once for each part of it.

        Args:
            request: The page reader's next request to its model.
            handler: Sends a request, and returns the model's reply.

        Returns:
            The reply or, for a long page, one that holds the `PageAnswer`
            joined from the replies to its parts.

        Raises:
            ModelRefusalError: If Claude declines a request that is not for
                a part.
            StructuredOutputValidationError: If the answer on a part is not
                in its form: it was cut off, say.
            anthropic.APIError: If an API call fails.
        """
        pages = [
            message
            for message in request.messages
            if isinstance(message, ToolMessage) and len(message.text) > PART_CHARS
        ]
        if not pages:
            return handler(request)
        settings = {**request.model_settings, "tool_choice": NO_TOOL}
        others = [
            message.model_copy(update={"content": READ_APART}) if message in pages else message
            for message in request.messages
        ]
        requests: list[ModelRequest[None]] = []
        for page in pages:
            place = request.messages.index(page)
            parts = SPLITTER.split_text(page.text)
            for number, part in enumerate(parts, start=1):
                text = f"Part {number} of {len(parts)} of the page:\n\n{part}"
                shown = page.model_copy(update={"content": text})
                messages = [*others[:place], shown, *others[place + 1 :]]
                asked = request.override(messages=messages, model_settings=settings)
                requests.append(asked)
        with ContextThreadPoolExecutor() as executor:
            replies = [executor.submit(handler, asked) for asked in requests]
        answers: list[PageAnswer] = []
        for number, reply in enumerate(replies, start=1):
            try:
                read = reply.result()
                answer = PageAnswer.model_validate(read.structured_response)
            except ModelRefusalError:
                unread = f"Part {number} of {len(replies)} could not be read."
                answer = PageAnswer(covers=unread, passages=[], links=[])
            answers.append(answer)
        covers = " ".join(answer.covers for answer in answers)
        passages = [passage for answer in answers for passage in answer.passages]
        links = [link for answer in answers for link in answer.links]
        joined = PageAnswer(covers=covers, passages=passages, links=links)
        written = joined.model_dump_json()
        message = AIMessage(written)
        return ModelResponse(result=[message], structured_response=joined)
