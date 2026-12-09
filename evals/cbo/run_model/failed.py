from dataclasses import dataclass


@dataclass
class Failed:
    """What LangSmith passes an evaluator as the outputs of a run that failed: {"output": None}."""

    output: None
