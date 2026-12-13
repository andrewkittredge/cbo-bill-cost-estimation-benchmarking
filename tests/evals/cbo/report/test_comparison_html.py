import re

from evals.cbo.dataset.reference.reference import Reference
from evals.cbo.report.comparison import Comparison
from evals.cbo.report.comparison_html import comparison_html
from tests.sample_cbo import sample_cbo
from tests.sample_glance import sample_glance


def written(comparison: Comparison) -> str:
    """The page for one run, with its tags and the space around them taken out."""
    html = comparison_html("cbo-1", [comparison])
    text = re.sub(r"<[^>]+>", " ", html)
    return re.sub(r"\s+", " ", text)


def reference() -> Reference:
    """CBO's estimate of the sample bill."""
    cbo = sample_cbo()
    return Reference(cbo_url="https://www.cbo.gov/publication/1", cbo=cbo, page="")


def test_cbo_s_box_is_beside_the_agent_s():
    """Each has its own headings and its own amounts."""
    glance = sample_glance()
    comparison = Comparison(case="hr1", reference=reference(), glance=glance, explanation=None)
    text = written(comparison)
    assert "H.R. 1, Sample Act" in text
    assert "CBO By Fiscal Year, Millions of Dollars 2027 2027-2031 2027-2036" in text
    assert "Direct Spending (Outlays) 8 60 130" in text
    assert "Agent By Fiscal Year, Millions of Dollars 2027 2027-2031 2027-2036" in text
    assert "Direct Spending (Outlays) 10 50 100" in text
    assert "Revenues * 1 2" in text


def test_a_failed_run_has_cbo_s_box_alone():
    """The case's id heads it, since there is no table to name the bill."""
    comparison = Comparison(case="hr1", reference=reference(), glance=None, explanation=None)
    text = written(comparison)
    assert "hr1" in text
    assert "The agent's run failed." in text
    assert "Agent By Fiscal Year" not in text


def test_text_is_escaped():
    """A bill's title is text, not markup."""
    glance = sample_glance()
    glance.bill = "<b>H.R. 1</b>"
    comparison = Comparison(case="hr1", reference=reference(), glance=glance, explanation=None)
    html = comparison_html("cbo-1", [comparison])
    assert "&lt;b&gt;H.R. 1&lt;/b&gt;" in html


def test_the_judge_s_explanation_is_written_as_html():
    """Its markdown is markup; HTML in it is text."""
    glance = sample_glance()
    explanation = "The agent is **32** under. <script>"
    comparison = Comparison(case="hr1", reference=reference(), glance=glance, explanation=explanation)
    html = comparison_html("cbo-1", [comparison])
    assert "Why the deficits differ" in html
    assert "<p>The agent is <strong>32</strong> under. &lt;script&gt;</p>" in html


def test_a_run_with_no_explanation_has_no_heading_for_one():
    """A failed run gets no feedback."""
    comparison = Comparison(case="hr1", reference=reference(), glance=None, explanation=None)
    html = comparison_html("cbo-1", [comparison])
    assert "Why the deficits differ" not in html
