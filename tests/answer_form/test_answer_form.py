from answer_form.answer_form import AnswerForm


class Sample(AnswerForm):
    """A form with one field."""

    amount: float
    """The amount, in millions of dollars."""


def test_a_fields_docstring_is_its_description():
    """A form that extends AnswerForm has its fields' docstrings in the schema Claude is sent."""
    schema = Sample.model_json_schema()
    amount = schema["properties"]["amount"]
    assert amount["description"] == "The amount, in millions of dollars."
