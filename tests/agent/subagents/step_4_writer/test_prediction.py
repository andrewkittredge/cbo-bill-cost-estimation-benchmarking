from agent.subagents.step_4_writer.prediction import Prediction
from tests.sample_glance import sample_glance


def test_a_prediction_written_out_reads_back():
    """Its table is nested under `table`, with no row for the deficit."""
    glance = sample_glance()
    fields = glance.model_dump()
    assert fields["table"]["periods"] == ["2027", "2027-2031", "2027-2036"]
    assert "deficit" not in fields["table"]
    assert Prediction.model_validate(fields) == glance
