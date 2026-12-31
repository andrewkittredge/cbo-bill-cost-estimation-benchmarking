from common.at_a_glance.column_cost import column_cost


def test_revenues_are_taken_from_the_spending():
    """Revenues raised lower the cost."""
    assert column_cost(130.0, 30.0, 659.0) == 130 - 30 + 659


def test_a_loss_of_revenues_adds_to_the_cost():
    """As an increase in spending does."""
    assert column_cost(15.0, -15.0, 0.0) == 30


def test_a_column_with_an_amount_not_estimated_has_no_cost():
    """Whichever of the three it is."""
    assert column_cost(130.0, 0.0, None) is None
    assert column_cost(None, 0.0, 659.0) is None
    assert column_cost(130.0, None, 659.0) is None
