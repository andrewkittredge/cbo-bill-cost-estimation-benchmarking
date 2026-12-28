import uuid

from build_dataset.find_cases.estimate import ID_LENGTH, NAMESPACE, Estimate


def estimate_of(bill_number: str, name: str) -> Estimate:
    """An estimate of the bill with the number and the name given."""
    return Estimate(
        title=f"{bill_number}, {name}",
        bill_number=bill_number,
        description="As passed by the House",
        cbo_url="https://www.cbo.gov/publication/1",
        published="2026-07-17",
    )


def test_the_case_id_is_the_bills_number_and_title():
    """As a slug."""
    estimate = estimate_of("H.R. 1", "Sample Act of 2026")
    assert estimate.case_id == "hr-1-sample-act-of-2026"


def test_two_bills_with_one_title_have_ids_of_their_own():
    """A bill and its companion in the other chamber are two cases."""
    house = estimate_of("H.R. 1", "Sample Act")
    senate = estimate_of("S. 1", "Sample Act")
    assert house.case_id == "hr-1-sample-act"
    assert senate.case_id == "s-1-sample-act"


def test_a_long_case_id_ends_before_the_word_that_does_not_fit():
    """It is cut there, to at most `ID_LENGTH` characters: no later word
    that would fit is added."""
    estimate = estimate_of("H.R. 1", "Snow Water Supply Forecasting Program Reauthorization Act of 2026")
    assert estimate.case_id == "hr-1-snow-water-supply-forecasting-program"
    assert len(estimate.case_id) <= ID_LENGTH


def test_the_example_id_is_derived_from_the_case_id():
    """So the experiment's `--case` finds the example."""
    estimate = estimate_of("H.R. 1", "Sample Act")
    assert estimate.example_id == uuid.uuid5(NAMESPACE, "hr-1-sample-act")
