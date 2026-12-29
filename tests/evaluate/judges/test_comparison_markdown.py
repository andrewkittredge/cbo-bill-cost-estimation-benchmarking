import re

from evaluate.judges.comparison_markdown import (
    comparison_markdown,
)
from tests.sample_cbo import sample_cbo
from tests.sample_glance import sample_glance


def written() -> str:
    """The sample comparison as markdown, each run of spaces as one."""
    cbo = sample_cbo()
    glance = sample_glance()
    markdown = comparison_markdown(cbo, glance.table)
    return re.sub(" +", " ", markdown)


def test_cbo_s_table_is_beside_the_agent_s():
    """CBO's whole table is on the left, the agent's on the right, an empty column between them."""
    markdown = written()
    heading = "By Fiscal Year, Millions of Dollars | 2027 | 2027-2031 | 2027-2036 |"
    assert f"| CBO: {heading} | Agent: {heading}" in markdown
    assert "| Direct Spending (Outlays) | 8 | 60 | 130 | | Direct Spending (Outlays) | 10 | 50 | 100 |" in markdown
    assert "| Revenues | not estimated | not estimated | not estimated | | Revenues | * | 1 | 2 |" in markdown
    assert "| 82 | 659 | not estimated | | Spending Subject to Appropriation (Outlays) | 67 | 426 | 460 |" in markdown

