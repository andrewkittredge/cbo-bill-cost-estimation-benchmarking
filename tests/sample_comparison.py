from typing import Any

# CBO's At a Glance box, as Claude copies it: the ten-year amount of spending
# subject to appropriation not estimated, and no figure read for revenues.
ROWS: dict[str, Any] = {
    "direct_spending": {"first": 8, "five": 60, "ten": 130},
    "revenues": {"first": None, "five": None, "ten": None},
    "deficit": {"first": 8, "five": 60, "ten": 130},
    "spending_subject_to_appropriation": {"first": 82, "five": 659, "ten": None},
}

# CBO's three components (the agent has the first, lacks the second, and the
# third is matched to a name the agent's estimate does not have), then one of
# the agent's that CBO lacks.
LINES: list[dict[str, Any]] = [
    {
        "cbo_title": "Geological Survey",
        "category": "spending_subject_to_appropriation",
        "first_year": 2027,
        "last_year": 2031,
        "cbo_total": 426,
        "component": "geological_survey",
        "note": "The same authorization.",
    },
    {
        "cbo_title": "National Science Foundation",
        "category": "spending_subject_to_appropriation",
        "first_year": 2027,
        "last_year": 2031,
        "cbo_total": 166,
        "component": "",
        "note": "The agent has no such component.",
    },
    {
        "cbo_title": "Survivor Benefits",
        "category": "direct_spending",
        "first_year": 2027,
        "last_year": 2036,
        "cbo_total": 130,
        "component": "made_up",
        "note": "CBO counts more | survivors.",
    },
    {
        "cbo_title": "",
        "category": "revenues",
        "first_year": 2027,
        "last_year": 2036,
        "cbo_total": None,
        "component": "permit_fees",
        "note": "CBO has none.",
    },
]


def sample_comparison() -> dict[str, Any]:
    """A comparison of CBO's estimate with the sample estimate, as Claude answers with it."""
    return {"read_estimate": True, "comment": "", "first_year": 2027, **ROWS, "lines": LINES}
