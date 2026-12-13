import json
from dataclasses import asdict

from evals.cbo.dataset.cases.case import Case
from evals.cbo.dataset.cases.load_cases import CASES_PATH


def save_cases(cases: list[Case]) -> None:
    """Write the eval's cases to cases.json, in place of what it holds.

    Args:
        cases: The cases, in the order to write them.
    """
    rows = [asdict(case) for case in cases]
    text = json.dumps(rows, indent=2, ensure_ascii=False)
    CASES_PATH.write_text(text + "\n", encoding="utf-8", newline="\n")
