import pytest

from evaluate.judges.estimate.dollars_text import dollars_text


@pytest.mark.parametrize(
    ("millions", "expected"),
    [
        (1234, r"\$1,234 million"),
        (-1234, r"-\$1,234 million"),
        (0, r"\$0 million"),
        (0.2, "*"),
        (-0.2, "*"),
    ],
)
def test_an_amount_has_its_dollar_sign_and_unit(millions: float, expected: str):
    """The minus sign is before the dollar sign, and an amount too small to show is an asterisk."""
    assert dollars_text(millions) == expected
