import uuid

from build_dataset.find_cases.estimate import ID_LENGTH, NAMESPACE, Estimate


def estimate_of(title: str) -> Estimate:
    """An estimate of H.R. 1 with the title given."""
    return Estimate(
        title=title,
        bill_number="H.R. 1",
        description="As passed by the House",
        cbo_url="https://www.cbo.gov/publication/1",
        published="2026-07-17",
    )


def test_the_case_id_is_the_bills_title_without_its_number():
    """As a slug."""
    estimate = estimate_of("H.R. 1, Sample Act of 2026")
    assert estimate.case_id == "sample-act-of-2026"


def test_a_long_case_id_ends_at_a_word():
    """It is cut to at most `ID_LENGTH` characters, between words."""
    estimate = estimate_of("H.R. 1, " + "Improving Accountability " * 4)
    assert estimate.case_id == "improving-accountability-improving-accountability"
    assert len(estimate.case_id) <= ID_LENGTH


def test_the_example_id_is_derived_from_the_case_id():
    """So the experiment's `--case` finds the example."""
    estimate = estimate_of("H.R. 1, Sample Act")
    assert estimate.example_id == uuid.uuid5(NAMESPACE, "sample-act")
