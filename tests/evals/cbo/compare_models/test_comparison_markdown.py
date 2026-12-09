import re

from agent.estimate.at_a_glance import at_a_glance
from evals.cbo.compare_models.comparison import Comparison
from evals.cbo.compare_models.comparison_markdown import comparison_markdown
from tests.sample_comparison import sample_comparison
from tests.sample_estimate import sample_estimate


def written() -> str:
    """The sample comparison as markdown, each run of spaces as one."""
    fields = sample_comparison()
    comparison = Comparison.model_validate(fields)
    estimate = sample_estimate()
    glance = at_a_glance(estimate)
    markdown = comparison_markdown(comparison, estimate, glance)
    return re.sub(" +", " ", markdown)


def test_at_a_glance_sets_cbo_s_amounts_beside_the_agent_s():
    """Each period has CBO's column, then the agent's."""
    markdown = written()
    assert "| CBO 2027 | Agent 2027 | CBO 2027-2031 | Agent 2027-2031 |" in markdown
    assert "| Direct Spending (Outlays) | 8 | 10 | 60 | 50 | 130 | 100 |" in markdown
    assert "| Revenues | not estimated | * | not estimated | 1 | not estimated | 2 |" in markdown
    assert "| 82 | 67 | 659 | 426 | not estimated | not estimated |" in markdown


def test_each_component_has_the_agent_s_amount_over_cbo_s_years():
    """The agent's amount is added up from its line item, over the line's period."""
    markdown = written()
    assert (
        "| Geological Survey | spending subject to appropriation | 2027-2031 | 426 "
        "| geological_survey | 426 | The same authorization. |"
    ) in markdown
    assert "| | revenues | 2027-2036 | | permit_fees | 2 | CBO has none. |" in markdown


def test_a_line_with_no_component_of_the_agent_s_has_no_amount():
    """Neither does one matched to a name the estimate lacks; a bar in a note is escaped."""
    markdown = written()
    assert "| 2027-2031 | 166 | | | The agent has no such component. |" in markdown
    assert r"| 130 | made_up | | CBO counts more \| survivors. |" in markdown
