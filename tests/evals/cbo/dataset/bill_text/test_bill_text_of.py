import io
import uuid
from typing import Any
from unittest.mock import Mock

import pytest
import requests
from langsmith.schemas import Example

from evals.cbo.dataset.bill_text import bill_text_of as bill_text_of_module
from evals.cbo.dataset.bill_text.bill_text_of import bill_text_of
from evals.cbo.dataset.cases.case import Case

BILL_URL = "https://www.govinfo.gov/content/pkg/BILLS-119hr1ih/html/BILLS-119hr1ih.htm"
CASE = Case(
    id="sample",
    bill="H.R. 1, Sample Act",
    question="?",
    bill_url=BILL_URL,
    cbo_millions=130,
    period="2027-2036",
    cbo_url="https://www.cbo.gov/publication/1",
    published="",
)


def saved_example(inputs: dict[str, Any]) -> Example:
    """The case's example as LangSmith holds it, with these inputs."""
    return Example(id=uuid.uuid4(), dataset_id=uuid.uuid4(), inputs=inputs)


def page(text: str) -> requests.Response:
    """What the site answers with: a page of this text."""
    response = requests.Response()
    response.status_code = 200
    response.url = BILL_URL
    response.headers["Content-Type"] = "text/plain; charset=utf-8"
    content = text.encode()
    response.raw = io.BytesIO(content)
    return response


def test_a_text_already_read_from_the_case_s_address_is_kept(monkeypatch: pytest.MonkeyPatch):
    """The bill is not fetched again."""
    get = Mock()
    monkeypatch.setattr(bill_text_of_module.requests, "get", get)
    saved = saved_example({"question": "?", "bill_url": BILL_URL, "bill_text": "A BILL"})
    assert bill_text_of(CASE, saved) == "A BILL"
    get.assert_not_called()


def test_a_new_case_s_text_is_read_from_its_address(monkeypatch: pytest.MonkeyPatch):
    """So is one whose address changed, or whose example has no text yet."""
    answers = [page("A BILL"), page("A BILL"), page("A BILL")]
    get = Mock(side_effect=answers)
    monkeypatch.setattr(bill_text_of_module.requests, "get", get)
    assert bill_text_of(CASE, None) == "A BILL"
    moved = saved_example({"question": "?", "bill_url": "https://example.com", "bill_text": "OLD"})
    assert bill_text_of(CASE, moved) == "A BILL"
    textless = saved_example({"question": "?"})
    assert bill_text_of(CASE, textless) == "A BILL"
    assert get.call_count == 3
    assert get.call_args.args == (BILL_URL,)
