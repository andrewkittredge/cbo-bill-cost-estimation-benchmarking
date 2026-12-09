import logging


def log_progress() -> None:
    """Show the eval's progress on the terminal as it runs.

    That is when each case starts and ends, and every page its
    subagents fetch. Each line has its time and
    the thread it ran on, which tells the cases running at once apart.
    """
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(threadName)s %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )
    # One line per HTTP request to Anthropic and LangSmith would bury the steps.
    http_log = logging.getLogger("httpx")
    http_log.setLevel(logging.WARNING)
