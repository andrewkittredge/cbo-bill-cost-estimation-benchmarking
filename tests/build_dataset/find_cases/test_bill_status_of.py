from unittest.mock import Mock

import pytest
import requests

from build_dataset.find_cases import bill_status_of as bill_status_of_module
from build_dataset.find_cases.bill_status import BillStatus
from build_dataset.find_cases.bill_status_of import bill_status_of
from build_dataset.find_cases.estimate import Estimate

ESTIMATE = Estimate(
    title="S. 410, An Act",
    bill_number="S. 410",
    description="As passed by the Senate on June 10, 2026",
    cbo_url="https://www.cbo.gov/publication/1",
    published="2026-10-16",
)


def answer(status_code: int, content: bytes) -> requests.Response:
    """What the site answers with."""
    response = requests.Response()
    response.status_code = status_code
    response._content = content  # pyright: ignore[reportPrivateUsage]
    return response


def test_the_record_is_read_from_the_bill_s_address(monkeypatch: pytest.MonkeyPatch):
    """One request, to the record of the bill's Congress, kind and number."""
    record = answer(200, b"<billStatus><bill/></billStatus>")
    get = Mock(return_value=record)
    monkeypatch.setattr(bill_status_of_module.requests, "get", get)
    assert bill_status_of(ESTIMATE, 118) == BillStatus(actions=[], texts=[])
    assert get.call_args.args == ("https://www.govinfo.gov/bulkdata/BILLSTATUS/118/s/BILLSTATUS-118s410.xml",)


def test_a_bill_govinfo_has_no_record_of_has_no_status(monkeypatch: pytest.MonkeyPatch):
    """The site answers 404, which is not a failure."""
    missing = answer(404, b"")
    get = Mock(return_value=missing)
    monkeypatch.setattr(bill_status_of_module.requests, "get", get)
    assert bill_status_of(ESTIMATE, 119) is None
