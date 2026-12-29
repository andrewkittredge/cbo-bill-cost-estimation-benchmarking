import pytest

from agent.subagents.step_4_writer.at_a_glance_table import AtAGlanceTable
from tests.sample_glance import sample_glance


def test_the_deficit_is_direct_spending_less_revenues():
    """Each period's, worked out from the two rows."""
    deficit = sample_glance().deficit
    assert deficit.first == pytest.approx(9.8)
    assert deficit.five == pytest.approx(49.0)
    assert deficit.ten == pytest.approx(98.0)


def test_a_table_written_out_has_the_deficit_and_reads_back():
    """The deficit's row is written, and worked out again when the table is read."""
    glance = sample_glance()
    fields = glance.model_dump()
    assert fields["deficit"]["ten"] == pytest.approx(98.0)
    assert AtAGlanceTable.model_validate(fields) == glance
