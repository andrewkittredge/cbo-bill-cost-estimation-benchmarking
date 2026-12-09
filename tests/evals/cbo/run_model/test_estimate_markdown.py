from evals.cbo.run_model.estimate_markdown import estimate_markdown
from tests.sample_estimate import sample_estimate


def test_at_a_glance_has_each_period() -> None:
    """At a Glance has each part of the budget over the three periods."""
    page = estimate_markdown(sample_estimate())
    assert "| By Fiscal Year, Millions of Dollars | 2027 | 2027-2031 | 2027-2036 |" in page
    assert "| Direct Spending (Outlays) | 10 | 50 | 100 |" in page
    assert "| Revenues | * | 1 | 2 |" in page
    assert "| Spending Subject to Appropriation (Outlays) | 67 | 426 | not estimated |" in page


def test_table_1_has_a_component_by_year_and_its_totals() -> None:
    """Table 1 has a component's figures by year, then over five and ten years."""
    page = estimate_markdown(sample_estimate())
    authority = "| &nbsp;&nbsp;Estimated Budget Authority | 92 | 92 | 92 | 92 | 92 | 0 | 0 | 0 | 0 | 0 | 460 | 460 |"
    outlays = "| &nbsp;&nbsp;Estimated Outlays | 67 | 87 | 90 | 91 | 91 | 30 | 4 | 0 | 0 | 0 | 426 | 460 |"
    assert authority in page
    assert outlays in page
    assert "| &nbsp;&nbsp;Estimated Revenues | * | * | * | * | * | * | * | * | * | * | 1 | 2 |" in page
    assert "Total, Estimated" not in page


def test_a_component_without_figures_is_marked_not_estimated() -> None:
    """A component no line item names is marked, in Table 1 and in its section."""
    estimate = sample_estimate()
    estimate.line_items = estimate.line_items[1:]
    page = estimate_markdown(estimate)
    assert "| &nbsp;&nbsp;Not estimated |" in page
    assert "Not estimated: no researcher answered" in page


def test_a_component_has_its_basis_and_inputs() -> None:
    """A component's section has its basis and a table of its inputs."""
    page = estimate_markdown(sample_estimate())
    assert "### Geological Survey" in page
    assert "Based on historical spending patterns." in page
    assert "| Applications pending | 40 | applications | [Permit statistics](https://example.gov/permits) | As of 2008. |" in page
