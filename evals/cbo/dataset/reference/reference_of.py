from langsmith.schemas import Example
from pydantic import TypeAdapter

from evals.cbo.dataset.cases.case import Case
from evals.cbo.dataset.read_cbo.read_cbo import read_cbo
from evals.cbo.dataset.reference.reference import Reference

# Reads a reference from the dict LangSmith keeps, and writes one as it.
REFERENCE_ADAPTER = TypeAdapter(Reference)


def reference_of(case: Case, saved: Example | None) -> Reference:
    """CBO's estimate for a case: its page and its At a Glance box.

    Args:
        case: The case.
        saved: The case's example in the LangSmith dataset, if it has one.

    Returns:
        What the saved example holds, when it was read from the case's page
        and has both the page and the box. Otherwise the estimate read from
        CBO's website now (`read_cbo`), so each estimate is fetched once.

    Raises:
        LLMError: If the estimate has to be read and could not be.
        anthropic.APIError: If an API call fails.
    """
    outputs = saved.outputs if saved and saved.outputs else {}
    match outputs:
        case {"cbo_url": case.cbo_url, "cbo": _, "page": _}:
            return REFERENCE_ADAPTER.validate_python(outputs)
        case _:
            return read_cbo(case.bill, case.cbo_url)
