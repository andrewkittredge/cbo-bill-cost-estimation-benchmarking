from types import SimpleNamespace
from typing import Any

from evals.cbo.report.comparison_of import comparison_of
from tests.sample_answer import sample_answer
from tests.sample_reference import CBO_URL, sample_reference


def row(outputs: dict[str, Any] | None) -> Any:
    """One of an experiment's results: a run of the sample case with these outputs."""
    run = SimpleNamespace(outputs=outputs)
    example = SimpleNamespace(metadata={"case": "hr1"}, outputs=sample_reference())
    return {"run": run, "example": example, "evaluation_results": {"results": []}}


def test_it_has_the_case_cbo_s_estimate_and_the_agent_s_table():
    """The table is read back from the run's outputs."""
    result = row(sample_answer())
    comparison = comparison_of(result)
    assert comparison.case == "hr1"
    assert comparison.reference.cbo_url == CBO_URL
    assert comparison.glance is not None
    assert comparison.glance.bill == "H.R. 1, Sample Act"


def test_a_failed_run_has_no_table():
    """A run that raised has no outputs."""
    result = row(None)
    comparison = comparison_of(result)
    assert comparison.glance is None
