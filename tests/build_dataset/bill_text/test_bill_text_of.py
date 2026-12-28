import io
from unittest.mock import Mock

import pytest
import requests

from build_dataset.bill_text import bill_text_of as bill_text_of_module
from build_dataset.bill_text.bill_text_of import bill_text_of

BILL_URL = "https://www.govinfo.gov/content/pkg/BILLS-119hr1ih/html/BILLS-119hr1ih.htm"


def page(text: str) -> requests.Response:
    """What the site answers with: a page of this text."""
    response = requests.Response()
    response.status_code = 200
    response.url = BILL_URL
    response.headers["Content-Type"] = "text/plain; charset=utf-8"
    content = text.encode()
    response.raw = io.BytesIO(content)
    return response


def test_the_text_is_read_from_the_bill_s_address(monkeypatch: pytest.MonkeyPatch):
    """One request, to the address given."""
    answer = page("A BILL")
    get = Mock(return_value=answer)
    monkeypatch.setattr(bill_text_of_module.requests, "get", get)
    assert bill_text_of(BILL_URL) == "A BILL"
    assert get.call_count == 1
    assert get.call_args.args == (BILL_URL,)


def test_a_text_the_site_does_not_publish_is_an_error(monkeypatch: pytest.MonkeyPatch):
    """govinfo.gov sends the request on to its error page, which answers 200."""
    sent_on = requests.Response()
    sent_on.status_code = 302
    sent_on.headers["Location"] = "https://www.govinfo.gov/error"
    get = Mock(return_value=sent_on)
    monkeypatch.setattr(bill_text_of_module.requests, "get", get)
    with pytest.raises(requests.HTTPError):
        bill_text_of(BILL_URL)
