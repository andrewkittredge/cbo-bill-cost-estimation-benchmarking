from langchain_core.messages import AIMessage

from build_dataset.authorization_source.authorization_source import AuthorizationSource
from build_dataset.authorization_source.authorization_source_of import (
    authorization_source_of,
)
from tests.fake_chat_model import FakeChatModel

BILL = "H.R. 1, Sample Act"
PAGE = "H.R. 1 would authorize the appropriation of $10 million annually over the 2027-2031 period."


def test_claude_is_sent_the_bill_the_figure_and_the_estimate_and_its_answer_returned():
    """The request holds the bill, the figure with its period and CBO's estimate."""
    answer = {"reason": "The bill names $10 million a year.", "specified_authorization": True}
    call = {"name": "AuthorizationSource", "args": answer, "id": "call_1"}
    reply = AIMessage("", tool_calls=[call])
    model = FakeChatModel(responses=[reply], requests=[])

    source = authorization_source_of(model, BILL, 1047, "2027-2031", PAGE)

    assert source == AuthorizationSource(reason="The bill names $10 million a year.", specified_authorization=True)
    (request,) = model.requests
    prompt = request[-1].text
    assert BILL in prompt
    assert "1,047 million dollars over 2027-2031" in prompt
    assert PAGE in prompt
