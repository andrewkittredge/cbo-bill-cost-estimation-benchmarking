import requests

from evals.cbo.dataset.bill_text.bill_text_of import HEADERS, TIMEOUT
from evals.cbo.dataset.find_cases.bill_urls import bill_urls
from evals.cbo.dataset.find_cases.estimate import Estimate


def bill_url_of(estimate: Estimate) -> str | None:
    """Where govinfo.gov publishes the text of an estimate's bill.

    Args:
        estimate: An estimate of one bill of the 119th Congress.

    Returns:
        The address of the version CBO scored, if govinfo.gov publishes it,
        otherwise of the bill as introduced (`bill_urls`): the first that
        answers a request from this machine. None if neither does.

    Raises:
        requests.RequestException: If a request fails.
    """
    for url in bill_urls(estimate):
        response = requests.head(url, headers=HEADERS, timeout=TIMEOUT)
        if response.status_code == 200:
            return url
    return None
