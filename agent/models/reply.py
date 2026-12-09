from typing import Annotated

from pydantic import BaseModel, Field


class Reply(BaseModel):
    """The agent's final answer: what it says to the person.

    The figures are read from its subagent's answer, not from this.
    """

    reply: Annotated[str, Field(description="One to three plain sentences with no markup.")]
