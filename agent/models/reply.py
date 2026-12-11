from typing import Annotated

from pydantic import BaseModel, Field

from agent.models.at_a_glance_table import AtAGlanceTable


class Reply(BaseModel):
    """The agent's final answer: what it says to the person, and the table."""

    reply: Annotated[str, Field(description="One to three plain sentences with no markup.")]
    glance: Annotated[
        AtAGlanceTable,
        Field(description="The table communicates_results answered with, copied exactly."),
    ]
