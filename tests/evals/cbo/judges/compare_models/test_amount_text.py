from evals.cbo.judges.compare_models.amount_text import amount_text


def test_an_amount_is_written_to_the_nearest_million():
    """Thousands are separated, and a decrease keeps its sign."""
    assert amount_text(12750.4) == "12,750"
    assert amount_text(-110.0) == "-110"
    assert amount_text(0.0) == "0"


def test_an_amount_under_half_a_million_is_an_asterisk():
    """Either way from zero, as a cost estimate prints an insignificant amount."""
    assert amount_text(0.2) == "*"
    assert amount_text(-0.49) == "*"


def test_no_amount_is_not_estimated():
    """None stands for a figure the estimate does not give."""
    assert amount_text(None) == "not estimated"
