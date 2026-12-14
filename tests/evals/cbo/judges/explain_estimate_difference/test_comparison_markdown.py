import re

from evals.cbo.judges.explain_estimate_difference.comparison_markdown import (
    comparison_markdown,
)
from tests.sample_cbo import sample_cbo
from tests.sample_glance import sample_glance


def written() -> str:
    """The sample comparison as markdown, each run of spaces as one."""
    cbo = sample_cbo()
    glance = sample_glance()
    markdown = comparison_markdown(cbo, glance)
    return re.sub(" +", " ", markdown)


def test_at_a_glance_sets_cbo_s_amounts_beside_the_agent_s():
    """Each period has CBO's column, then the agent's."""
    markdown = written()
    assert "| CBO 2027 | Agent 2027 | CBO 2027-2031 | Agent 2027-2031 |" in markdown
    assert "| Direct Spending (Outlays) | 8 | 10 | 60 | 50 | 130 | 100 |" in markdown
    assert "| Revenues | not estimated | * | not estimated | 1 | not estimated | 2 |" in markdown
    assert "| 82 | 67 | 659 | 426 | not estimated | 460 |" in markdown

