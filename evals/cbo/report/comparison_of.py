from typing import Any, cast

from langsmith.evaluation._runner import ExperimentResultRow

from agent.models.at_a_glance_table import AtAGlanceTable
from evals.cbo.dataset.reference.reference_of import REFERENCE_ADAPTER
from evals.cbo.judges.explain_estimate_difference.explain_estimate_difference import KEY
from evals.cbo.report.comparison import Comparison


def comparison_of(row: ExperimentResultRow) -> Comparison:
    """What the experiment's page shows of one run: CBO's estimate and the agent's.

    Args:
        row: One of the experiment's results: a run, its example and its
            feedback.

    Returns:
        The case, CBO's estimate from the example's reference outputs,
        the agent's table from the run's outputs (None when the run failed)
        and the judge's explanation, the comment of the feedback
        `estimate_difference`: None when there is none.

    Raises:
        ValidationError: If the example's reference outputs are not a
            `Reference`, or the run's table is not an `AtAGlanceTable`.
    """
    example = row["example"]
    metadata = example.metadata or {}
    reference = REFERENCE_ADAPTER.validate_python(example.outputs)
    run = row["run"]
    outputs = cast("dict[str, Any] | None", run.outputs) or {}  # pyright: ignore[reportUnknownMemberType]
    match outputs:
        case {"glance": table} if table is not None:
            glance = AtAGlanceTable.model_validate(table)
        case _:
            glance = None
    results = row["evaluation_results"].get("results", [])
    comments = (result.comment for result in results if result.key == KEY)
    explanation = next(comments, None)
    return Comparison(
        case=metadata["case"],
        reference=reference,
        glance=glance,
        explanation=explanation,
    )
