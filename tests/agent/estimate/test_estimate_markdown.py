import re

from agent.estimate.at_a_glance import at_a_glance
from agent.estimate.estimate_markdown import estimate_markdown
from tests.sample_estimate import sample_estimate

# A run of spaces, or of the dashes of a table's rule: tabulate pads cells.
PADDING = re.compile(r" +")


def written() -> str:
    """The sample estimate as markdown, each run of spaces as one."""
    estimate = sample_estimate()
    glance = at_a_glance(estimate)
    markdown = estimate_markdown(estimate, glance)
    return PADDING.sub(" ", markdown)


def test_at_a_glance_has_cbo_s_rows_and_periods():
    """The box's four rows over the three periods, then its questions."""
    markdown = written()
    assert "| By Fiscal Year, Millions of Dollars | 2027 | 2027-2031 | 2027-2036 |" in markdown
    assert "| Direct Spending (Outlays) | 10 | 50 | 100 |" in markdown
    assert "| Revenues | * | 1 | 2 |" in markdown
    assert "| Increase or Decrease (-) in the Deficit | 10 | 49 | 98 |" in markdown
    assert "| Spending Subject to Appropriation (Outlays) | 67 | 426 | not estimated |" in markdown
    assert "| Statutory pay-as-you-go procedures apply? | Yes |" in markdown
    assert "10-year periods beginning in 2037? | No |" in markdown
    assert "| Contains private-sector mandate? | No |" in markdown


def test_the_table_has_each_component_s_figures_by_year():
    """Authority and outlays for a spending component, with both totals."""
    markdown = written()
    assert "Table 1. Estimated Budgetary Effects of H.R. 1, Sample Act" in markdown
    assert "| **Increases in Spending Subject to Appropriation** |" in markdown
    assert "| **Geological Survey** |" in markdown
    assert "| Estimated Authorization | 92 | 92 | 92 | 92 | 92 | 0 | 0 | 0 | 0 | 0 | 460 | 460 |" in markdown
    assert "| Estimated Outlays | 67 | 87 | 90 | 91 | 91 | 30 | 4 | 0 | 0 | 0 | 426 | 460 |" in markdown
    assert "| Estimated Revenues | * | * | * | * | * | * | * | * | * | * | 1 | 2 |" in markdown
    # One component in each part of the budget: no part needs a total.
    assert "Total Changes" not in markdown


def test_each_component_has_its_basis_and_inputs():
    """The component's name, what it rests on and where each input came from."""
    markdown = written()
    assert "### Survivor Benefits (`survivor_benefits`)" in markdown
    assert "Based on historical spending patterns." in markdown
    assert "| Applications pending | 40 applications | [Permit statistics](https://example.gov/permits) | As of 2008. |" in markdown


def test_a_component_without_figures_says_so():
    """A component no analyst answered for is listed as not estimated."""
    estimate = sample_estimate()
    estimate.line_items = estimate.line_items[:2]
    glance = at_a_glance(estimate)
    markdown = estimate_markdown(estimate, glance)
    assert "### Permit Fees (`permit_fees`)" in markdown
    assert "Not estimated." in markdown
    assert "Estimated Revenues" not in markdown
