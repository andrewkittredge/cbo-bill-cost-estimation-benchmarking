from langsmith import Client

from evals.cbo.dataset.sync_dataset import DATASET

PUBLIC_DATASET = "cbo-cost-estimates"
DESCRIPTION = """\
Bills of the 119th Congress, each with a request to predict the At a Glance \
table of the Congressional Budget Office's cost estimate of it, the bill's \
text and CBO's own estimate."""


def publish_dataset(client: Client) -> str:
    """Publish a copy of the LangSmith dataset that anyone with its link can read.

    A share link of a dataset shows its experiments too, so the eval's own
    dataset stays private: its examples are copied to a second dataset,
    `PUBLIC_DATASET`, which has no experiments, and that one is shared.
    Creates the copy on first use; after that its examples are deleted and
    copied again, and its link stays the same.

    Args:
        client: The LangSmith client.

    Returns:
        The address of the public copy.
    """
    if client.has_dataset(dataset_name=PUBLIC_DATASET):
        public = client.read_dataset(dataset_name=PUBLIC_DATASET)
        old = client.list_examples(dataset_id=public.id)  # pyright: ignore[reportUnknownMemberType]
        old_ids = [example.id for example in old]
        if old_ids:
            client.delete_examples(old_ids)
    else:
        public = client.create_dataset(PUBLIC_DATASET, description=DESCRIPTION)  # pyright: ignore[reportUnknownMemberType]
    examples = client.list_examples(dataset_name=DATASET)  # pyright: ignore[reportUnknownMemberType]
    copies = [
        {"inputs": example.inputs, "outputs": example.outputs, "metadata": example.metadata}
        for example in examples
    ]
    client.create_examples(dataset_id=public.id, examples=copies)  # pyright: ignore[reportUnknownMemberType]
    share = client.share_dataset(public.id)
    return share["url"]  # pyright: ignore[reportTypedDictNotRequiredAccess]


if __name__ == "__main__":
    # `python -m evals.cbo.dataset.lang_chain.publish_dataset`: publish
    # the copy and print its address. Needs LANGSMITH_API_KEY.
    langsmith_client = Client()
    url = publish_dataset(langsmith_client)
    print(url)
