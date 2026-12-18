from functools import partial

from leak_resistant_web_fetch import block_url as module

BLOCKED = ["cbo.gov", "congress.gov/congressional-report"]
block_url = partial(module.block_url, blocked_domains=BLOCKED)


def test_a_blocked_site_and_its_subdomains_are_blocked():
    """CBO's site is refused whatever the page, with or without www."""
    assert block_url("https://cbo.gov")
    assert block_url("https://www.cbo.gov/publication/62877")


def test_a_site_blocked_under_a_path_is_blocked_there_only():
    """congress.gov's committee reports are refused, its bills are not."""
    assert block_url("https://www.congress.gov/congressional-report/119th-congress/house-report/1")
    assert not block_url("https://www.congress.gov/bill/119th-congress/house-bill/2102/text")
