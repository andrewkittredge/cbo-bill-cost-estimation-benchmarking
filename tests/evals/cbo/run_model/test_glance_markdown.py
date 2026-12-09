from evals.cbo.run_model.glance_markdown import glance_markdown
from tests.sample_glance import sample_glance


def test_the_table_has_each_row_over_the_three_periods():
    """An amount under half a million dollars is an asterisk."""
    glance = sample_glance()
    page = glance_markdown(glance)
    assert "| By Fiscal Year, Millions of Dollars | 2027 | 2027-2031 | 2027-2036 |" in page
    assert "| Direct Spending (Outlays) | 10 | 50 | 100 |" in page
    assert "| Revenues | * | 1 | 2 |" in page
    assert "| Increase or Decrease (-) in the Deficit | 10 | 49 | 98 |" in page
    assert "| Spending Subject to Appropriation (Outlays) | 67 | 426 | 460 |" in page


def test_the_page_names_the_bill_and_gives_the_basis():
    """The bill heads the page and the basis ends it."""
    glance = sample_glance()
    page = glance_markdown(glance)
    assert page.startswith("# H.R. 1, Sample Act")
    assert "Based on historical spending patterns." in page
