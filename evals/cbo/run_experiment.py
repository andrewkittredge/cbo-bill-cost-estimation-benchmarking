import uuid
from collections.abc import Callable
from typing import Any

from langsmith import Client

from agent.llm.model import MODEL
from evals.cbo.dataset.example_of import NAMESPACE
from evals.cbo.dataset.sync_dataset import DATASET
from evals.cbo.judges.explain_deficit_difference.explain_deficit_difference import (
    explain_deficit_difference,
)
from evals.cbo.run_model.blocked import BLOCKED
from evals.cbo.run_model.run_model import run_model


def run_experiment(case_ids: list[str], repetitions: int) -> None:
    """Run the eval as one LangSmith experiment.

    Over the LangSmith dataset as it stands (`python -m evals.cbo.dataset.sync_dataset`
    builds it from cases.json; this does not): has the agent prepare a cost
    estimate for each case's bill, and has Claude explain why its deficit
    differs from CBO's (`explain_deficit_difference`). That is the only evaluator
    run: `compare_models` and `at_a_glance_scores` are not. LangSmith prints
    where to see the experiment.

    Args:
        case_ids: The ids of the cases to run. Empty: every case.
        repetitions: How many times to run each case.
    """
    client = Client()
    if case_ids:
        example_ids = [uuid.uuid5(NAMESPACE, case_id) for case_id in case_ids]
        data = client.list_examples(dataset_name=DATASET, example_ids=example_ids)  # pyright: ignore[reportUnknownMemberType]
    else:
        data = DATASET
    evaluators: list[Callable[..., Any]] = [explain_deficit_difference]
    client.evaluate(  # pyright: ignore[reportUnknownMemberType]
        run_model,
        data=data,
        evaluators=evaluators,
        experiment_prefix="cbo",
        metadata={"model": MODEL, "blocked_domains": BLOCKED},
        num_repetitions=repetitions,
        max_concurrency=2,
    )
