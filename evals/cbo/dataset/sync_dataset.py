import uuid
from typing import Any

from langsmith import Client
from tqdm import tqdm

from evals.cbo.dataset.bill_text.bill_text_of import bill_text_of
from evals.cbo.dataset.cases.case import Case
from evals.cbo.dataset.cases.load_cases import load_cases
from evals.cbo.dataset.example.example_of import NAMESPACE, example_of
from evals.cbo.dataset.example.same_example import same_example
from evals.cbo.dataset.reference.reference_of import reference_of

DATASET = "cbo-estimate-replication"
DESCRIPTION = """\
Requests for the At a Glance table of a cost estimate of a bill, each with \
the bill's text and the Congressional Budget Office's own estimate. Synced from evals/cbo/dataset/cases/cases.json."""


def sync_dataset(client: Client, cases: list[Case]) -> None:
    """Make the LangSmith dataset hold exactly the cases.

    Creates the dataset on first use, then adds the new cases, updates the
    changed ones and deletes the examples whose case is gone. Unchanged
    examples are left alone, so a run that changes nothing makes no new
    dataset version.

    Each example's inputs are the case's question and the text of its bill,
    read from the case's `bill_url` the first time the case is synced, or
    when its `bill_url` changes (`bill_text_of`).

    Each example's reference output is CBO's estimate: the whole page, as
    the API's web fetch returned it, and its At a Glance box. Both are read
    from the case's `cbo_url` with a Claude call (`read_cbo`) the first time
    the case is synced, or when its `cbo_url` changes. After that what the
    example already holds is kept (`reference_of`).

    Args:
        client: The LangSmith client.
        cases: The cases from cases.json.

    Raises:
        LLMError: If a case's estimate has to be read and could not be.
        anthropic.APIError: If an API call fails.
        requests.RequestException: If a bill's text has to be read and the
            request fails.
        MarkItDownException: If a bill's text came back as something that
            could not be read.
    """
    if client.has_dataset(dataset_name=DATASET):
        dataset = client.read_dataset(dataset_name=DATASET)
    else:
        dataset = client.create_dataset(DATASET, description=DESCRIPTION)  # pyright: ignore[reportUnknownMemberType]
    examples = client.list_examples(dataset_id=dataset.id)  # pyright: ignore[reportUnknownMemberType]
    saved = {example.id: example for example in examples}
    wanted: list[dict[str, Any]] = []
    for case in tqdm(cases, desc="Reading bills and CBO's estimates", unit="case"):
        example_id = uuid.uuid5(NAMESPACE, case.id)
        saved_example = saved.get(example_id)
        bill_text = bill_text_of(case, saved_example)
        reference = reference_of(case, saved_example)
        example = example_of(case, bill_text, reference)
        wanted.append(example)
    wanted_ids = {example["id"] for example in wanted}
    new = [example for example in wanted if example["id"] not in saved]
    changed = [
        example
        for example in wanted
        if example["id"] in saved and not same_example(saved[example["id"]], example)
    ]
    gone = [example_id for example_id in saved if example_id not in wanted_ids]
    if new:
        client.create_examples(dataset_id=dataset.id, examples=new)  # pyright: ignore[reportUnknownMemberType]
    if changed:
        client.update_examples(dataset_id=dataset.id, updates=changed)  # pyright: ignore[reportUnknownMemberType]
    if gone:
        client.delete_examples(gone)


if __name__ == "__main__":
    # `python -m evals.cbo.dataset.sync_dataset`: sync the cases in cases.json.
    # Needs LANGSMITH_API_KEY and ANTHROPIC_API_KEY.
    langsmith_client = Client()
    file_cases = load_cases()
    sync_dataset(langsmith_client, file_cases)
