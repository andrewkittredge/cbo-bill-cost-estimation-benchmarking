import os
import uuid
from collections.abc import Callable
from functools import partial
from typing import Any

from langsmith import Client
from langsmith.env import get_git_info

from build_dataset.find_cases.estimate import NAMESPACE
from build_dataset.sync_dataset import DATASET
from evaluate.judges.estimate.explain_estimate_difference import (
    explain_estimate_difference,
)
from evaluate.run_model.blocked import BLOCKED
from evaluate.run_model.run_model import run_model

ESTIMATED: dict[str, Any] = {"specified_authorization": False}
"""The metadata of the cases the experiment runs over when none is named:
those whose spending subject to appropriation CBO estimated. Where it is the
spending of amounts the law names in dollars (a specified authorization, as
`authorization_source_of` found when the case was added), predicting it is
adding them up, which the eval is not of."""


def run_experiment(
    case_ids: list[str],
    limit: int | None,
    repetitions: int,
    model_name: str,
    searcher_model_name: str,
    trace: bool,
) -> None:
    """Run the eval as one LangSmith experiment.

    Over the LangSmith dataset as it stands (`python -m build_dataset.sync_dataset`
    adds cases to it; this does not), without the cases whose spending
    subject to appropriation is a specified authorization (`ESTIMATED`) unless they are named:
    has the agent, on the model
    named, prepare a cost
    estimate for each case's bill, and has Claude explain why its total cost
    differs from CBO's (`explain_estimate_difference`), the eval's one evaluator. LangSmith prints
    where to see the experiment. Its name is the git branch checked out, then the
    model's id, then `searcher-` and the searcher's model's id, with `claude-run-` before them when Claude
    Code ran it (`CLAUDECODE` is set in the shells Claude Code starts).

    Without `trace` the experiment is still made, with each run's inputs, its
    answer and the evaluator's feedback, but the steps under a run are not sent
    to LangSmith: not the agent's (see `run_model`), nor the evaluator's call of
    Claude. Those are most of what an experiment uploads: every request of
    every subagent, with the pages it read. Such an experiment has no token
    counts or costs, and its feedback does not link to an evaluator's run.

    Args:
        case_ids: The ids of the cases to run, a specified authorization
            or not. Empty: every case not marked a specified authorization.
        limit: The most cases to run, in the order LangSmith lists the
            dataset's examples. None: all of those.
        repetitions: How many times to run each case.
        model_name: The id of the Claude model the agent's subagents use.
            The judge's model is `MODEL` whichever this is.
        searcher_model_name: The id of the Claude model the searcher uses.
        trace: Whether the steps under each run are sent to LangSmith.
    """
    client = Client()
    example_ids = [uuid.uuid5(NAMESPACE, case_id) for case_id in case_ids]
    match case_ids:
        case []:
            metadata = ESTIMATED
        case _:
            metadata = None
    data = client.list_examples(  # pyright: ignore[reportUnknownMemberType]
        dataset_name=DATASET,
        example_ids=example_ids or None,
        limit=limit,
        metadata=metadata,
    )
    evaluators: list[Callable[..., Any]] = [explain_estimate_difference]
    target = partial(run_model, model_name, searcher_model_name, trace)
    runner = "claude-run-" if "CLAUDECODE" in os.environ else ""
    git_info = get_git_info()
    branch = git_info.get("branch")
    client.evaluate(  # pyright: ignore[reportUnknownMemberType]
        target,
        data=data,
        evaluators=evaluators,
        experiment_prefix=f"{runner}{branch}-{model_name}-searcher-{searcher_model_name}",
        metadata={
            "model": model_name,
            "searcher_model": searcher_model_name,
            "blocked_domains": BLOCKED,
            "trace": trace,
        },
        num_repetitions=repetitions,
        max_concurrency=6,
        disable_evaluator_tracing=not trace,
    )
