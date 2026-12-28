import argparse
from operator import attrgetter
from pathlib import Path

from datasets import Dataset  # pyright: ignore[reportMissingTypeStubs]
from huggingface_hub import HfApi
from langsmith import Client

from build_dataset.hugging_face.hub_row import HUB_ROWS_ADAPTER
from build_dataset.hugging_face.hub_row_of import hub_row_of
from build_dataset.sync_dataset import DATASET

CARD = Path(__file__).parent / "README.md"


def publish_dataset(client: Client, hub: HfApi, repo: str) -> None:
    """Publish the LangSmith dataset as a public dataset on the Hugging Face Hub.

    Creates the Hub dataset on first use, uploads its card (README.md, beside
    this file), then replaces its one split, `test`, with a row for each
    example of the LangSmith dataset. The card goes first: the push adds the
    columns to its front matter and keeps its text.

    Args:
        client: The LangSmith client.
        hub: The Hugging Face client, signed in with a token that may write.
        repo: The Hub dataset, as 'user/name'.

    Raises:
        huggingface_hub.errors.HfHubHTTPError: If the Hub refuses a request.
    """
    examples = client.list_examples(dataset_name=DATASET)  # pyright: ignore[reportUnknownMemberType]
    rows = [hub_row_of(example) for example in examples]
    rows.sort(key=attrgetter("id"))
    records = HUB_ROWS_ADAPTER.dump_python(rows)
    hub.create_repo(repo, repo_type="dataset", exist_ok=True)
    hub.upload_file(
        path_or_fileobj=CARD,
        path_in_repo="README.md",
        repo_id=repo,
        repo_type="dataset",
    )
    dataset = Dataset.from_list(records)  # pyright: ignore[reportUnknownMemberType]
    dataset.push_to_hub(repo, split="test")  # pyright: ignore[reportUnknownMemberType]


if __name__ == "__main__":
    # `python -m build_dataset.hugging_face.publish_dataset --repo user/name`:
    # publish the dataset. Needs LANGSMITH_API_KEY and a Hugging Face login
    # (`hf auth login`) that may write.
    parser = argparse.ArgumentParser(
        description="Publish the dataset on the Hugging Face Hub."
    )
    parser.add_argument("--repo", required=True, help="the Hub dataset, as 'user/name'")
    arguments = parser.parse_args()
    langsmith_client = Client()
    hub_client = HfApi()
    publish_dataset(langsmith_client, hub_client, arguments.repo)
