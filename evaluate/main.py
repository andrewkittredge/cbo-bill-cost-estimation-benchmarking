import argparse

from evaluate.log_progress import log_progress
from evaluate.run_experiment import run_experiment
from llm.model import MODEL

DESCRIPTION = """\
Run the CBO eval as a LangSmith experiment: have the agent prepare a cost \
estimate for each case in the dataset with CBO's pages blocked, then have \
Claude explain why its direct spending and its spending subject to \
appropriation differ from CBO's. A case whose spending subject to \
appropriation is the spending of amounts the law names (a specified \
authorization) is run only when named with --case. Needs LANGSMITH_API_KEY and ANTHROPIC_API_KEY."""


def main() -> None:
    """Run the eval as the command line asks: `python -m evaluate`."""
    parser = argparse.ArgumentParser(prog="python -m evaluate", description=DESCRIPTION)
    parser.add_argument(
        "--case",
        action="append",
        default=[],
        help="the id of a case to run; repeat for several (default: every case not marked a specified authorization)",
    )
    parser.add_argument(
        "--limit",
        type=int,
        help="the most cases to run (default: all of them)",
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
    parser.add_argument(
        "--searcher-model",
        help="the id of the Claude model the researcher's searcher uses (default: --model's)",
    )
    parser.add_argument(
        "--no-trace",
        dest="trace",
        action="store_false",
        help="send LangSmith each run's inputs, answer and feedback, not the agent's steps under it: less to upload (the evaluator's call is still traced)",
    )
    args = parser.parse_args()
    searcher_model = args.searcher_model or args.model
    log_progress()
    run_experiment(
        args.case, args.limit, args.repetitions, args.model, searcher_model, args.trace
    )
