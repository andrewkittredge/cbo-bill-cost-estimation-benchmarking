from dataclasses import dataclass
from typing import Literal


@dataclass
class Turn:
    """One message of the dialogue between the user and the agent."""

    role: Literal["user", "assistant"]
    text: str
