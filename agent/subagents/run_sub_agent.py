from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from deepagents.backends.utils import create_file_data
from langchain_core.messages import HumanMessage
from langgraph.graph.state import CompiledStateGraph  # pyright: ignore[reportMissingTypeStubs]

from agent.models.estimate_state import EstimateState
from common.load_jinja_template import load_jinja_template

PROMPT_PATH = Path(__file__).with_name("prompt.md.jinja")
"""The Jinja template, beside this file, of the message a subagent is sent."""

PROMPT_TEMPLATE = load_jinja_template(PROMPT_PATH)
"""The message a subagent is sent: the bill and its version, then each answer
it is given, as JSON, in tags named for the answer's field."""

BILL_PATH = "/bill.md"
"""The file the bill's text is put in, among the files a subagent reads with
its file tools. The instructions.md of the reader, the researcher and the
analyst name it."""


@dataclass
class RunSubAgent:
    """A node of the graph: runs one step's subagent and keeps its answer.

    The graph's state carries the answers from one step to the next. The
    subagent sees none of the state but what this sends it: the bill, its
    version and the answers of earlier steps that its step needs, each written out as
    JSON from the answer the earlier subagent gave, so no figure or word of
    it can change on the way.
    """

    subagent: CompiledStateGraph[Any, Any, Any, Any]
    """The step's subagent: a deep agent whose answer (its run's
    `structured_response`) is in its step's form."""

    given: Sequence[str]
    """The fields of the state the subagent is sent after the bill and version:
    the answers of the earlier steps its step needs, in the order sent."""

    answer: str
    """The field of the state the subagent's answer is kept in."""

    def __call__(self, state: EstimateState) -> dict[str, Any]:
        """Run the subagent once, on the bill, its version and the answers it is given.

        It starts with the bill's text in the file BILL_PATH.

        Args:
            state: What the run holds so far: the bill, its version, its text
                and the answers of the steps before this one.

        Returns:
            The update to the state: the subagent's answer, under `answer`.

        Raises:
            jinja2.UndefinedError: If an answer it is to be given is not in
                the state: its step has not run.
            ModelRefusalError: If Claude declines to answer the subagent.
            StructuredOutputValidationError: If the subagent's answer is not
                in its form: it was cut off, say.
            anthropic.APIError: If an API call fails.
        """
        prompt = PROMPT_TEMPLATE.render(state=state, given=self.given)
        message = HumanMessage(prompt)
        bill_file = create_file_data(state.bill_text)
        started = {"messages": [message], "files": {BILL_PATH: bill_file}}
        result = self.subagent.invoke(  # pyright: ignore[reportUnknownMemberType]
            started,
            output_keys=["structured_response"],
        )
        return {self.answer: result["structured_response"]}
