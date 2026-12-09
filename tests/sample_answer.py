from typing import Any

from pydantic import TypeAdapter

from evals.cbo.run_model.answer import Answer
from evals.cbo.run_model.estimate_markdown import estimate_markdown
from tests.sample_estimate import sample_estimate

ANSWER_ADAPTER = TypeAdapter(Answer)


def sample_answer() -> dict[str, Any]:
    """What `run_model` returns for the sample estimate: the dict LangSmith passes an evaluator."""
    estimate = sample_estimate()
    markdown = estimate_markdown(estimate)
    answer = Answer(markdown=markdown, reply="", estimate=estimate, pages=[])
    return ANSWER_ADAPTER.dump_python(answer)
