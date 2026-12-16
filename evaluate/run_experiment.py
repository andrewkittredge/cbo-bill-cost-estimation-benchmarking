import logging
import uuid
from collections.abc import Callable
from functools import partial
from itertools import groupby
from operator import attrgetter
from pathlib import Path
from typing import Any

from langsmith import Client

from build_dataset.example.example_of import NAMESPACE
from build_dataset.sync_dataset import DATASET
from evaluate.judges.explain_estimate_difference import (
    explain_estimate_difference,
)
from evaluate.report.comparison_html import comparison_html
from evaluate.report.comparison_of import comparison_of
from evaluate.run_model.blocked import BLOCKED
from evaluate.run_model.run_model import run_model

log = logging.getLogger(__name__)

# Where an experiment's pages are written: a folder in the working directory.
OUTPUT = Path("output")


def run_experiment(
    case_ids: list[str],
    limit: int | None,
    repetitions: int,
    model_name: str,
) -> None:
    """Run the eval as one LangSmith experiment.

    Over the LangSmith dataset as it stands (`python -m build_dataset.sync_dataset`
    adds cases to it; this does not): has the agent, on the model
    named, prepare a cost
    estimate for each case's bill, and has Claude explain why its deficit
    differs from CBO's (`explain_estimate_difference`), the eval's one evaluator. LangSmith prints
    where to see the experiment. When it ends, writes a page of HTML for
    each case, with CBO's At a Glance box beside the agent's table for each
    of its runs (`comparison_html`): a file in the folder `output` of the
    working directory, named after the case, which is named after its bill,
    then the experiment, which is named after the model
    (`match-act-cbo-claude-opus-5-5-31c64a32.html`).

    Args:
        case_ids: The ids of the cases to run. Empty: every case.
        limit: The most cases to run, in the order LangSmith lists the
            dataset's examples. None: all of them.
        repetitions: How many times to run each case.
        model_name: The id of the Claude model the agent's subagents use.
            The judge's model is `MODEL` whichever this is.
    """
    client = Client()
    example_ids = [uuid.uuid5(NAMESPACE, case_id) for case_id in case_ids]
    data = client.list_examples(  # pyright: ignore[reportUnknownMemberType]
        dataset_name=DATASET,
        example_ids=example_ids or None,
        limit=limit,
    )
    evaluators: list[Callable[..., Any]] = [explain_estimate_difference]
    target = partial(run_model, model_name)
    results = client.evaluate(  # pyright: ignore[reportUnknownMemberType]
        target,
        data=data,
        evaluators=evaluators,
        experiment_prefix=f"cbo-{model_name}",
        metadata={"model": model_name, "blocked_domains": BLOCKED},
        num_repetitions=repetitions,
        max_concurrency=2,
    )
    comparisons = [comparison_of(row) for row in results]
    of_case = attrgetter("case")
    ordered = sorted(comparisons, key=of_case)
    OUTPUT.mkdir(exist_ok=True)
    for case, runs in groupby(ordered, key=of_case):
        title = f"{case}-{results.experiment_name}"
        html = comparison_html(title, list(runs))
        path = OUTPUT / f"{title}.html"
        path.write_text(html, encoding="utf-8")
        absolute = path.resolve()
        log.info("wrote %s", absolute)
