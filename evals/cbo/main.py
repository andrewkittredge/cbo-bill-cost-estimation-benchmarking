import argparse

from evals.cbo.log_progress import log_progress
from evals.cbo.run_experiment import run_experiment
from llm.model import MODEL

DESCRIPTION = """\
Run the CBO eval as a LangSmith experiment: have the agent prepare a cost \
estimate for each case in cases.json with CBO's pages blocked, then have \
Claude copy the At a Glance box of CBO's estimate, which is set beside \
its own. Needs LANGSMITH_API_KEY and ANTHROPIC_API_KEY."""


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
    parser.add_argument(
        "--model",
        default=MODEL,
        help=f"the id of the Claude model the agent uses (default: {MODEL})",
    )
    args = parser.parse_args()
    log_progress()
    run_experiment(args.case, args.repetitions, args.model)
