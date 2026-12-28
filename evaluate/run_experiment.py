import os
import uuid
from collections.abc import Callable
from functools import partial
from typing import Any

from langsmith import Client
from langsmith.env import get_git_info

from build_dataset.find_cases.estimate import NAMESPACE
from build_dataset.sync_dataset import DATASET
from evaluate.judges.explain_estimate_difference import (
    explain_estimate_difference,
)
from evaluate.run_model.blocked import BLOCKED
from evaluate.run_model.run_model import run_model


def run_experiment(
    case_ids: list[str],
    limit: int | None,
    repetitions: int,
    model_name: str,
    searcher_model_name: str,
) -> None:
    """Run the eval as one LangSmith experiment.

    Over the LangSmith dataset as it stands (`python -m build_dataset.sync_dataset`
    adds cases to it; this does not): has the agent, on the model
    named, prepare a cost
    estimate for each case's bill, and has Claude explain why its figure
    differs from CBO's headline figure (`explain_estimate_difference`), the eval's one evaluator. LangSmith prints
    where to see the experiment. Its name is the git branch checked out, then the
    model's id, then `searcher-` and the searcher's model's id, with `claude-run-` before them when Claude
    Code ran it (`CLAUDECODE` is set in the shells Claude Code starts).

    Args:
        case_ids: The ids of the cases to run. Empty: every case.
        limit: The most cases to run, in the order LangSmith lists the
            dataset's examples. None: all of them.
        repetitions: How many times to run each case.
        model_name: The id of the Claude model the agent's subagents use.
            The judge's model is `MODEL` whichever this is.
        searcher_model_name: The id of the Claude model the searcher uses.
    """
    client = Client()
    example_ids = [uuid.uuid5(NAMESPACE, case_id) for case_id in case_ids]
    data = client.list_examples(  # pyright: ignore[reportUnknownMemberType]
        dataset_name=DATASET,
        example_ids=example_ids or None,
        limit=limit,
    )
    evaluators: list[Callable[..., Any]] = [explain_estimate_difference]
    target = partial(run_model, model_name, searcher_model_name)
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
        },
        num_repetitions=repetitions,
        max_concurrency=6,
    )
