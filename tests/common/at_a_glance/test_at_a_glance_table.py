from common.at_a_glance.at_a_glance_table import AtAGlanceTable
from tests.sample_cbo import sample_cbo


def test_a_table_kept_with_a_deficit_row_is_read_without_it():
    """An example made before the row was dropped still has it: it is passed over."""
    table = sample_cbo()
    kept = table.model_dump()
    kept["deficit"] = {"first": 8, "five": 60, "ten": 130}
    assert AtAGlanceTable.model_validate(kept) == table


def test_an_amount_not_estimated_is_none():
    """As CBO's spending subject to appropriation over ten years."""
    table = sample_cbo()
    assert table.spending_subject_to_appropriation.ten is None
    assert table.spending_subject_to_appropriation.five == 659
