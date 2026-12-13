import argparse
from pathlib import Path

from slugify import slugify
from tqdm import tqdm

from evals.cbo.dataset.cases.case import Case
from evals.cbo.dataset.cases.load_cases import load_cases
from evals.cbo.dataset.cases.save_cases import save_cases
from evals.cbo.dataset.find_cases.bill_url_of import bill_url_of
from evals.cbo.dataset.find_cases.headline_of import headline_of
from evals.cbo.dataset.find_cases.is_candidate import is_candidate
from evals.cbo.dataset.find_cases.read_feed import read_feed
from evals.cbo.dataset.read_cbo.read_cbo import read_cbo
from llm.llm_error import LLMError

# What the agent is asked, with the bill and the version CBO scored to fill in.
QUESTION_PATH = Path(__file__).with_name("question.md")
QUESTION_TEMPLATE = QUESTION_PATH.read_text(encoding="utf-8").strip()

# The longest a case's id may be, in characters.
ID_LENGTH = 50


def find_cases(count: int) -> None:
    """Add cases to cases.json from CBO's newest cost estimates.

    Reads CBO's list of estimates (`read_feed`) and goes down it, newest
    first, past the estimates that already are cases. An estimate becomes a
    case when govinfo.gov publishes its bill's text (`bill_url_of`), its At
    a Glance box can be read (`read_cbo`, one Claude call for each estimate
    tried) and the box has a headline figure that is not zero
    (`headline_of`). cases.json is written after each case, so what was
    found is kept if a later call fails. A progress bar counts the cases
    added, and each estimate added or passed over is listed above it.

    Args:
        count: How many cases to add. Fewer are added if the list runs out.

    Raises:
        LLMError: If CBO's list could not be read.
        anthropic.APIError: If an API call fails.
        requests.RequestException: If a request to govinfo.gov fails.
    """
    cases = load_cases()
    known_urls = {case.cbo_url for case in cases}
    estimates = read_feed()
    candidates = [estimate for estimate in estimates if is_candidate(estimate, known_urls)]
    with tqdm(total=count, desc="Finding cases", unit="case") as progress:
        for estimate in candidates:
            if progress.n == count:
                break
            name = estimate.title.removeprefix(estimate.bill_number + ", ")
            case_id = slugify(name, max_length=ID_LENGTH, word_boundary=True)
            taken = {case.id for case in cases}
            if case_id in taken:
                progress.write(f"skipped (a case is named {case_id}): {estimate.title}")
                continue
            bill_url = bill_url_of(estimate)
            if bill_url is None:
                progress.write(f"skipped (no text on govinfo.gov): {estimate.title}")
                continue
            try:
                reference = read_cbo(estimate.title, estimate.cbo_url)
            except LLMError as error:
                progress.write(f"skipped ({error}): {estimate.title}")
                continue
            headline = headline_of(reference.cbo)
            if headline is None:
                progress.write(f"skipped (no budgetary effect): {estimate.title}")
                continue
            version = estimate.description[0].lower() + estimate.description[1:]
            case = Case(
                id=case_id,
                bill=estimate.title,
                question=QUESTION_TEMPLATE.format(bill=estimate.title, version=version),
                bill_url=bill_url,
                cbo_millions=headline.millions,
                period=headline.period,
                cbo_url=estimate.cbo_url,
                published=estimate.published,
            )
            cases.append(case)
            save_cases(cases)
            progress.update(1)
            progress.write(f"added {case_id}: {headline.millions:,.0f} over {headline.period}")


if __name__ == "__main__":
    # `python -m evals.cbo.dataset.find_cases.find_cases --count 5`: add five
    # cases to cases.json. Needs ANTHROPIC_API_KEY.
    parser = argparse.ArgumentParser(description="Add cases from CBO's newest cost estimates.")
    parser.add_argument("--count", type=int, default=10, help="how many cases to add")
    arguments = parser.parse_args()
    find_cases(arguments.count)
