import argparse

from evals.cbo.log_progress import log_progress
from evals.cbo.run_experiment import run_experiment

DESCRIPTION = """\
Run the CBO eval as a LangSmith experiment: build and research a model for \
each case in cases.json with CBO's pages blocked, score its figure against \
CBO's, have Claude compare its method with CBO's estimate and set CBO's \
model beside it line by line. Needs LANGSMITH_API_KEY, and the Anthropic credentials the \
app itself uses."""


def main() -> None:
    """Run the eval as the command line asks: `python -m evals.cbo`."""
    parser = argparse.ArgumentParser(prog="python -m evals.cbo", description=DESCRIPTION)
    parser.add_argument(
        "--case",
        action="append",
        default=[],
        help="the id of a case to run; repeat for several (default: every case)",
    )
    parser.add_argument(
        "--repetitions",
        type=int,
        default=1,
        help="how many times to run each case (default: 1)",
    )
    args = parser.parse_args()
    log_progress()
    run_experiment(args.case, args.repetitions)
