from typing import Any

from pydantic import TypeAdapter

from agent.estimate.at_a_glance import at_a_glance
from agent.estimate.estimate_markdown import estimate_markdown
from evals.cbo.run_model.answer import Answer
from tests.sample_estimate import sample_estimate

ANSWER_ADAPTER = TypeAdapter(Answer)


def sample_answer() -> dict[str, Any]:
    """What `run_model` returns for the sample estimate: the dict LangSmith passes an evaluator."""
    estimate = sample_estimate()
    glance = at_a_glance(estimate)
    markdown = estimate_markdown(estimate, glance)
    answer = Answer(reply="", estimate=estimate, glance=glance, markdown=markdown, pages=[])
    return ANSWER_ADAPTER.dump_python(answer)
