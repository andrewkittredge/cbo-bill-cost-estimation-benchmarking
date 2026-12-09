from dataclasses import dataclass, field


@dataclass
class ContextItem:
    """A question about the user's situation, with the answer once given."""

    question: str
    # Empty until the question is answered.
    answer: str = ""
    # The choices when the question is multiple choice. Empty for free text.
    options: list[str] = field(default_factory=list[str])
