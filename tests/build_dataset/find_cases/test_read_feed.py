from unittest.mock import Mock

import pytest
import requests

from build_dataset.find_cases import read_feed as read_feed_module
from build_dataset.find_cases.read_feed import read_feed

FEED = b"""\
<?xml version="1.0" encoding="utf-8"?>
<response><item key="0"><Title>S. 410, Caf\xc3\xa9 Act</Title>\
<Date>Fri, 16 Oct 2026 10:02:00 -0400</Date><Link>https://www.cbo.gov/publication/1</Link>\
<Description>As passed by the Senate on June 10, 2026</Description>\
<Bill_Number>S. 410</Bill_Number></item></response>"""


def answer(status_code: int, content: bytes) -> requests.Response:
    """What the site answers with."""
    response = requests.Response()
    response.status_code = status_code
    response._content = content  # pyright: ignore[reportPrivateUsage]
    return response


def test_the_list_is_read_with_one_request(monkeypatch: pytest.MonkeyPatch):
    """To CBO's list of the Congress, whose bytes are read as the encoding it declares."""
    listed = answer(200, FEED)
    get = Mock(return_value=listed)
    monkeypatch.setattr(read_feed_module.requests, "get", get)
    estimates = read_feed(118)
    assert [estimate.title for estimate in estimates] == ["S. 410, Café Act"]
    assert get.call_args.args == ("https://www.cbo.gov/rss/118congress-cost-estimates.xml",)


def test_a_list_the_site_refuses_is_an_error(monkeypatch: pytest.MonkeyPatch):
    """As cbo.gov refuses a script that asks for an estimate's page."""
    refused = answer(403, b"")
    get = Mock(return_value=refused)
    monkeypatch.setattr(read_feed_module.requests, "get", get)
    with pytest.raises(requests.HTTPError):
        read_feed(119)
