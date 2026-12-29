import argparse

from langsmith import Client
from tqdm import tqdm

from build_dataset.authorization_source.authorization_source_of import (
    authorization_source_of,
)
from build_dataset.bill_text.bill_text_of import bill_text_of
from build_dataset.example.case_example import CASE_EXAMPLE_ADAPTER
from build_dataset.example.lang_smith_example import lang_smith_example
from build_dataset.find_cases.bill_status_of import bill_status_of
from build_dataset.find_cases.bill_url_of import bill_url_of
from build_dataset.find_cases.has_budgetary_effect import has_budgetary_effect
from build_dataset.find_cases.is_candidate import is_candidate
from build_dataset.find_cases.read_feed import read_feed
from build_dataset.read_cbo.read_cbo import read_cbo
from llm.chat_model import chat_model
from llm.llm_error import LLMError
from llm.model import MODEL

DATASET = "cbo-cost-estimates-v3"
DESCRIPTION = """\
Bills to predict the At a Glance table of a cost estimate of, each with \
its version, its text and the Congressional Budget Office's own estimate. Found in \
CBO's list of its newest cost estimates."""

def sync_dataset(client: Client, count: int, congress: int) -> None:
    """Add cases to the LangSmith dataset from a Congress's newest cost estimates.

    Creates the dataset on first use. Reads CBO's list of the Congress's estimates
    (`read_feed`) and goes down it, newest first, past the estimates the
    dataset already holds. An estimate becomes a case when govinfo.gov
    publishes the text CBO scored of its bill (`bill_url_of`, which goes by
    govinfo.gov's record of the bill, `bill_status_of`), its page and At a
    Glance table can be read (`read_cbo`, one Claude call for each estimate
    tried) and one of the table's two figures the agent is scored on is not
    zero (`has_budgetary_effect`: direct spending over ten years, spending
    subject to appropriation over five). An estimate passed over because
    that text is not published is tried again by a later run, when it may
    be. Where the spending subject to appropriation is not zero, Claude then
    says whether it is a specified authorization
    (`authorization_source_of`, one call more for each such case added): such a case
    is added all the same, marked in its metadata, and the experiment leaves
    it out. The
    bill's text is then read (`bill_text_of`) and the case is written to
    the dataset as an example (`lang_smith_example`), one at a time, so what was
    found is kept if a later call fails. The examples the dataset already
    holds are left as they are. A progress bar counts the cases added, and
    each estimate added or passed over is listed above it.

    Args:
        client: The LangSmith client.
        count: How many cases to add. Fewer are added if the list runs out.
        congress: The number of the Congress whose estimates are read, as 119.

    Raises:
        requests.RequestException: If the request to cbo.gov for its list or
            one to govinfo.gov fails, or cbo.gov has no list of the Congress.
        anthropic.APIError: If an API call fails.
        langchain_core.exceptions.OutputParserException: If Claude's answer
            on where the spending subject to appropriation comes from is
            not in its form.
        xml.etree.ElementTree.ParseError: If CBO's list or govinfo.gov's
            record of a bill is not XML.
        MarkItDownException: If a bill's text came back as something that
            could not be read.
    """
    if client.has_dataset(dataset_name=DATASET):
        dataset = client.read_dataset(dataset_name=DATASET)
    else:
        dataset = client.create_dataset(DATASET, description=DESCRIPTION)  # pyright: ignore[reportUnknownMemberType]
    examples = client.list_examples(dataset_id=dataset.id)  # pyright: ignore[reportUnknownMemberType]
    saved = list(examples)
    saved_ids = {example.id for example in saved}
    known_urls = {example.outputs["cbo_url"] for example in saved if example.outputs}
    estimates = read_feed(congress)
    model = chat_model(MODEL)
    candidates = [estimate for estimate in estimates if is_candidate(estimate, known_urls)]
    with tqdm(total=count, desc="Finding cases", unit="case") as progress:
        for estimate in candidates:
            if progress.n == count:
                break
            if estimate.example_id in saved_ids:
                progress.write(f"skipped (a case is named {estimate.case_id}): {estimate.title}")
                continue
            status = bill_status_of(estimate, congress)
            if status is None:
                progress.write(f"skipped (no record on govinfo.gov): {estimate.title}")
                continue
            bill_url = bill_url_of(estimate, status)
            if bill_url is None:
                progress.write(f"skipped (the text CBO scored is not on govinfo.gov): {estimate.title}")
                continue
            try:
                reference = read_cbo(estimate.title, estimate.cbo_url)
            except LLMError as error:
                progress.write(f"skipped ({error}): {estimate.title}")
                continue
            table = reference.cbo
            if not has_budgetary_effect(table):
                progress.write(f"skipped (no budgetary effect): {estimate.title}")
                continue
            appropriated = table.spending_subject_to_appropriation.five
            match appropriated:
                case None | 0:
                    specified_authorization = False
                case _:
                    period = table.periods[1]
                    source = authorization_source_of(model, estimate.title, appropriated, period, reference.page)
                    specified_authorization = source.specified_authorization
            bill_text = bill_text_of(bill_url)
            example = lang_smith_example(
                estimate,
                bill_url,
                bill_text,
                reference,
                specified_authorization,
            )
            example_dict = CASE_EXAMPLE_ADAPTER.dump_python(example)
            client.create_examples(dataset_id=dataset.id, examples=[example_dict])  # pyright: ignore[reportUnknownMemberType]
            saved_ids.add(estimate.example_id)
            progress.update(1)
            kind = "a specified authorization, left out of the experiment" if specified_authorization else "estimated"
            direct = table.direct_spending.ten
            progress.write(
                f"added {estimate.case_id}: direct spending {direct} over {table.periods[2]}, "
                f"spending subject to appropriation {appropriated} over {table.periods[1]}, "
                f"in millions of dollars ({kind})"
            )


if __name__ == "__main__":
    # `python -m build_dataset.sync_dataset --count 5 --congress 120`: add five
    # cases to the dataset from the 120th Congress's estimates. Needs
    # LANGSMITH_API_KEY and ANTHROPIC_API_KEY.
    parser = argparse.ArgumentParser(description="Add cases from CBO's newest cost estimates.")
    parser.add_argument("--count", type=int, default=10, help="how many cases to add")
    parser.add_argument("--congress", type=int, default=119, help="the Congress whose estimates are read")
    arguments = parser.parse_args()
    langsmith_client = Client()
    sync_dataset(langsmith_client, arguments.count, arguments.congress)
