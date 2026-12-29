from evaluate.judges.figure import Figure
from evaluate.judges.figures_of import figures_of
from tests.sample_cbo import sample_cbo
from tests.sample_glance import sample_glance


def test_the_first_is_direct_spending_over_ten_years():
    """CBO's 130 beside the agent's 100, under the third column of CBO's table."""
    cbo = sample_cbo()
    glance = sample_glance()
    direct, _ = figures_of(cbo, glance.table)
    assert direct == Figure(
        row="Direct Spending (Outlays)",
        period="2027-2036",
        cbo_millions=130,
        agent_millions=100,
    )


def test_the_second_is_appropriated_spending_over_five_years():
    """CBO's 659 beside the agent's 426, under the second column."""
    cbo = sample_cbo()
    glance = sample_glance()
    _, appropriated = figures_of(cbo, glance.table)
    assert appropriated == Figure(
        row="Spending Subject to Appropriation (Outlays)",
        period="2027-2031",
        cbo_millions=659,
        agent_millions=426,
    )


def test_a_figure_cbo_did_not_estimate_has_no_amount_of_cbo_s():
    """The agent's is still beside it."""
    cbo = sample_cbo()
    cbo.direct_spending.ten = None
    glance = sample_glance()
    direct, _ = figures_of(cbo, glance.table)
    assert direct.cbo_millions is None
    assert direct.agent_millions == 100
