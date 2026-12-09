from typing import Literal, get_args

from pydantic import BaseModel

from agent.models.context_question import ContextQuestion
from agent.models.rationale_source import RationaleSource
from agent.models.variable import Variable

# The values `question_type` can take.
QuestionType = Literal["formula", "other"]

# The `question_type` of a question a formula can answer.
FORMULA = "formula"

# The values `category` can take: a subject area a question is filed under,
# or empty when there is no formula.
Category = Literal[
    "",
    "architecture",
    "business",
    "economics",
    "education",
    "energy",
    "engineering",
    "environment",
    "finance",
    "general",
    "health",
    "science",
    "technology",
    "transportation",
]
CATEGORY_NAMES: tuple[str, ...] = get_args(Category)

# The subject areas.
CATEGORIES = tuple(name for name in CATEGORY_NAMES if name)


class Proposal(BaseModel):
    """The agent's answer to a message: what it says, and a formula if the
    question can be answered with one."""

    # First, so Claude decides whether a formula can answer the question
    # before writing one.
    question_type: QuestionType
    # What the agent says to the user.
    reply: str
    # The question the formula answers, with the dialogue folded into one
    # sentence. The rest is empty when a formula can't answer the question.
    question: str
    # The subject area the question is filed under.
    category: Category
    name: str
    expression: str
    unit: str
    variables: list[Variable]
    # Why the formula has this form, and the pages that back it.
    rationale: str
    rationale_sources: list[RationaleSource]
    context_questions: list[ContextQuestion]
