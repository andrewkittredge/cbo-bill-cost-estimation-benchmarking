from langsmith import Client

from evals.cbo.dataset.case import Case
from evals.cbo.dataset.example_of import example_of
from evals.cbo.dataset.same_example import same_example

DATASET = "formula-harness-cbo"
DESCRIPTION = """\
Questions about what a bill costs, each with the Congressional Budget \
Office's figure. Synced from evals/cbo/dataset/cases.json."""


def sync_dataset(client: Client, cases: list[Case]) -> None:
    """Make the LangSmith dataset hold exactly the cases.

    Creates the dataset on first use, then adds the new cases, updates the
    changed ones and deletes the examples whose case is gone. Unchanged
    examples are left alone, so a run that changes nothing makes no new
    dataset version.

    Args:
        client: The LangSmith client.
        cases: The cases from cases.json.
    """
    if client.has_dataset(dataset_name=DATASET):
        dataset = client.read_dataset(dataset_name=DATASET)
    else:
        dataset = client.create_dataset(DATASET, description=DESCRIPTION)
    examples = client.list_examples(dataset_id=dataset.id)
    saved = {example.id: example for example in examples}
    wanted = [example_of(case) for case in cases]
    wanted_ids = {example["id"] for example in wanted}
    new = [example for example in wanted if example["id"] not in saved]
    changed = [
        example
        for example in wanted
        if example["id"] in saved and not same_example(saved[example["id"]], example)
    ]
    gone = [example_id for example_id in saved if example_id not in wanted_ids]
    if new:
        client.create_examples(dataset_id=dataset.id, examples=new)
    if changed:
        client.update_examples(dataset_id=dataset.id, updates=changed)
    if gone:
        client.delete_examples(gone)
