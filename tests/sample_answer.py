from typing import Any

from pydantic import TypeAdapter

from evals.cbo.run_model.answer import Answer
from evals.cbo.run_model.glance_markdown import glance_markdown
from tests.sample_glance import sample_glance

ANSWER_ADAPTER = TypeAdapter(Answer)


def sample_answer() -> dict[str, Any]:
    """What `run_model` returns for the sample table: the dict LangSmith passes an evaluator."""
    glance = sample_glance()
    markdown = glance_markdown(glance)
    answer = Answer(markdown=markdown, reply="", glance=glance, pages=[])
    return ANSWER_ADAPTER.dump_python(answer)
