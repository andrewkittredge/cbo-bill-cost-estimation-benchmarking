from agent.models.component import Component
from agent.models.cost_estimate import CostEstimate
from agent.models.estimate_input import EstimateInput
from agent.models.line_item import LineItem
from agent.models.outline import Outline
from agent.models.year_figure import YearFigure

FIRST_YEAR = 2027

# What the survey is authorized each year, and what it then spends.
SURVEY_AUTHORITY = [92.0, 92.0, 92.0, 92.0, 92.0, 0.0, 0.0, 0.0, 0.0, 0.0]
SURVEY_OUTLAYS = [67.0, 87.0, 90.0, 91.0, 91.0, 30.0, 4.0, 0.0, 0.0, 0.0]


def sample_outline() -> Outline:
    """An outline with one component in each part of the budget."""
    survey = Component(
        name="geological_survey",
        title="Geological Survey",
        category="spending_subject_to_appropriation",
        description="Section 2 authorizes $92 million a year for 2027 through 2031.",
    )
    benefits = Component(
        name="survivor_benefits",
        title="Survivor Benefits",
        category="direct_spending",
        description="Section 3 makes more survivors eligible.",
    )
    fees = Component(
        name="permit_fees",
        title="Permit Fees",
        category="revenues",
        description="Section 4 sets a fee of $1,000 per permit.",
    )
    return Outline(
        bill="H.R. 1, Sample Act",
        version="As ordered reported on July 21, 2026",
        summary="H.R. 1 would do three things.",
        first_year=FIRST_YEAR,
        assumptions="CBO assumes enactment by the end of 2026.",
        components=[survey, benefits, fees],
        pay_as_you_go_applies=True,
        increases_long_term_direct_spending=False,
        increases_long_term_deficits=False,
        intergovernmental_mandate=False,
        private_sector_mandate=False,
    )


def sample_item(name: str, authority: list[float], amounts: list[float]) -> LineItem:
    """A line item with these figures for the ten years from FIRST_YEAR."""
    years = [
        YearFigure(fiscal_year=FIRST_YEAR + index, budget_authority=authority[index], amount=amount)
        for index, amount in enumerate(amounts)
    ]
    applications = EstimateInput(
        name="Applications pending",
        value=40,
        unit="applications",
        source_url="https://example.gov/permits",
        source_title="Permit statistics",
        note="As of 2008.",
    )
    return LineItem(
        name=name,
        years=years,
        basis="Based on historical spending patterns.",
        inputs=[applications],
        confidence="medium",
    )


def sample_estimate() -> CostEstimate:
    """An estimate with figures for each of the sample outline's components."""
    outline = sample_outline()
    survey = sample_item("geological_survey", SURVEY_AUTHORITY, SURVEY_OUTLAYS)
    benefits = sample_item("survivor_benefits", [10.0] * 10, [10.0] * 10)
    fees = sample_item("permit_fees", [0.0] * 10, [0.2] * 10)
    return CostEstimate(outline=outline, line_items=[survey, benefits, fees])
