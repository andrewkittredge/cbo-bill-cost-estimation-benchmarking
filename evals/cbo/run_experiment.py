import logging
import uuid
from collections.abc import Callable
from pathlib import Path
from typing import Any

from langsmith import Client

from evals.cbo.dataset.example.example_of import NAMESPACE
from evals.cbo.dataset.sync_dataset import DATASET
from evals.cbo.judges.explain_deficit_difference.explain_deficit_difference import (
    explain_deficit_difference,
)
from evals.cbo.report.comparison_html import comparison_html
from evals.cbo.report.comparison_of import comparison_of
from evals.cbo.run_model.blocked import BLOCKED
from evals.cbo.run_model.run_model import run_model
from llm.model import MODEL

log = logging.getLogger(__name__)

# Where an experiment's page is written: a folder in the working directory.
OUTPUT = Path("output")


def run_experiment(case_ids: list[str], repetitions: int) -> None:
    """Run the eval as one LangSmith experiment.

    Over the LangSmith dataset as it stands (`python -m evals.cbo.dataset.sync_dataset`
    builds it from cases.json; this does not): has the agent prepare a cost
    estimate for each case's bill, and has Claude explain why its deficit
    differs from CBO's (`explain_deficit_difference`), the eval's one evaluator. LangSmith prints
    where to see the experiment. When it ends, writes a page of HTML with
    CBO's At a Glance box beside the agent's table for each run
    (`comparison_html`): a file in the folder `output` of the working directory,
    named after the experiment.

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
    results = client.evaluate(  # pyright: ignore[reportUnknownMemberType]
        run_model,
        data=data,
        evaluators=evaluators,
        experiment_prefix="cbo",
        metadata={"model": MODEL, "blocked_domains": BLOCKED},
        num_repetitions=repetitions,
        max_concurrency=2,
    )
    comparisons = [comparison_of(row) for row in results]
    html = comparison_html(results.experiment_name, comparisons)
    OUTPUT.mkdir(exist_ok=True)
    path = OUTPUT / f"{results.experiment_name}.html"
    path.write_text(html, encoding="utf-8")
    absolute = path.resolve()
    log.info("wrote %s", absolute)
