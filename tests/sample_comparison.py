from typing import Any

# CBO's At a Glance box, as Claude copies it: the ten-year amount of spending
# subject to appropriation not estimated, and no figure read for revenues.
ROWS: dict[str, Any] = {
    "direct_spending": {"first": 8, "five": 60, "ten": 130},
    "revenues": {"first": None, "five": None, "ten": None},
    "deficit": {"first": 8, "five": 60, "ten": 130},
    "spending_subject_to_appropriation": {"first": 82, "five": 659, "ten": None},
}


def sample_comparison() -> dict[str, Any]:
    """A comparison of CBO's estimate with the sample estimate, as Claude answers with it."""
    return {"read_estimate": True, "comment": "", "first_year": 2027, **ROWS}
