from pydantic import BaseModel


class ContextQuestion(BaseModel):
    """A question about a fact only the user knows that changes the values."""

    question: str
    # The choices when the question is multiple choice; empty for free text.
    options: list[str]
