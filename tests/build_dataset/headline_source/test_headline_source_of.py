from langchain_core.messages import AIMessage

from build_dataset.find_cases.headline import Headline
from build_dataset.headline_source.headline_source import HeadlineSource
from build_dataset.headline_source.headline_source_of import headline_source_of
from tests.fake_chat_model import FakeChatModel

BILL = "H.R. 1, Sample Act"
PAGE = "H.R. 1 would authorize the appropriation of $10 million annually over the 2027-2031 period."


def test_claude_is_sent_the_bill_the_figure_and_the_estimate_and_its_answer_returned():
    """The request holds the bill, the figure with its period and CBO's estimate."""
    answer = {"reason": "The bill names $10 million a year.", "specified_authorization": True}
    call = {"name": "HeadlineSource", "args": answer, "id": "call_1"}
    reply = AIMessage("", tool_calls=[call])
    model = FakeChatModel(responses=[reply], requests=[])
    headline = Headline(millions=1047, period="2027-2031")

    source = headline_source_of(model, BILL, headline, PAGE)

    assert source == HeadlineSource(reason="The bill names $10 million a year.", specified_authorization=True)
    (request,) = model.requests
    prompt = request[-1].text
    assert BILL in prompt
    assert "1,047 million dollars over 2027-2031" in prompt
    assert PAGE in prompt
