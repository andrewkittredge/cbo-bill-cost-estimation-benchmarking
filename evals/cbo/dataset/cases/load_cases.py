import json
from pathlib import Path

from evals.cbo.dataset.cases.case import Case

CASES_PATH = Path(__file__).parent / "cases.json"


def load_cases() -> list[Case]:
    """Read the eval's cases from cases.json.

    Returns:
        The cases, in the file's order.
    """
    text = CASES_PATH.read_text(encoding="utf-8")
    rows = json.loads(text)
    return [Case(**row) for row in rows]
