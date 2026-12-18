from pydantic import BaseModel, ConfigDict


class AnswerForm(BaseModel):
    """A form Claude fills in: its answer, or a part of one.

    The docstring of each field is its description in the form Claude is
    given, so it is written for Claude.
    """

    model_config = ConfigDict(use_attribute_docstrings=True)
    """Pydantic's settings, which every form that extends this one inherits:
    a field's docstring is its description in the form's JSON schema.
    Without it pydantic leaves the docstrings out, and Claude would not see
    them."""
