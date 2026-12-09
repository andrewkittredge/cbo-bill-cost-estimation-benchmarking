import uuid
from collections.abc import Callable
from typing import Any

from langsmith import Client

from agent.model import MODEL
from evals.cbo.compare_models.compare_models import compare_models
from evals.cbo.dataset.example_of import NAMESPACE
from evals.cbo.dataset.load_cases import load_cases
from evals.cbo.dataset.sync_dataset import DATASET, sync_dataset
from evals.cbo.judge_method.judge_method import judge_method
from evals.cbo.run_model.blocked import BLOCKED
from evals.cbo.run_model.run_model import run_model
from evals.cbo.score_model.score_model import score_model


def run_experiment(case_ids: list[str], repetitions: int) -> None:
    """Run the eval as one LangSmith experiment.

    Syncs cases.json to the LangSmith dataset, builds and researches a model
    for each case's question, scores its figure against CBO's (`score_model`),
    has Claude compare its method with CBO's estimate (`judge_method`) and
    has Claude set CBO's model beside it line by line (`compare_models`).
    LangSmith prints where to see the experiment.

    Args:
        case_ids: The ids of the cases to run. Empty: every case.
        repetitions: How many times to run each case.
    """
    client = Client()
    cases = load_cases()
    sync_dataset(client, cases)
    if case_ids:
        example_ids = [uuid.uuid5(NAMESPACE, case_id) for case_id in case_ids]
        data = client.list_examples(dataset_name=DATASET, example_ids=example_ids)  # pyright: ignore[reportUnknownMemberType]
    else:
        data = DATASET
    # LangSmith's types leave out an evaluator that answers with a list of
    # scores, which `score_model` does and LangSmith takes.
    evaluators: list[Callable[..., Any]] = [score_model, judge_method, compare_models]
    client.evaluate(  # pyright: ignore[reportUnknownMemberType]
        run_model,
        data=data,
        evaluators=evaluators,
        experiment_prefix="cbo",
        metadata={"model": MODEL, "blocked_domains": BLOCKED},
        num_repetitions=repetitions,
        max_concurrency=2,
    )
