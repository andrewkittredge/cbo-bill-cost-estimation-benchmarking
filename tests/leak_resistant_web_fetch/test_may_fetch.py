from functools import partial

from leak_resistant_web_fetch import may_fetch as module

BLOCKED = ["cbo.gov", "congress.gov/congressional-report"]
may_fetch = partial(module.may_fetch, blocked_domains=BLOCKED)


def test_a_blocked_site_and_its_subdomains_may_not_be_fetched():
    """CBO's site is refused whatever the page, with or without www."""
    assert not may_fetch("https://cbo.gov")
    assert not may_fetch("https://www.cbo.gov/publication/62877")


def test_a_site_blocked_under_a_path_is_refused_there_only():
    """congress.gov's committee reports are refused, its bills are not."""
    assert not may_fetch("https://www.congress.gov/congressional-report/119th-congress/house-report/1")
    assert may_fetch("https://www.congress.gov/bill/119th-congress/house-bill/2102/text")


def test_a_site_whose_name_ends_like_a_blocked_one_may_be_fetched():
    """Only the site itself and its subdomains are blocked."""
    assert may_fetch("https://notcbo.gov/page")


def test_only_web_addresses_may_be_fetched():
    """A file on this machine is not a page."""
    assert not may_fetch("file:///C:/Users/secret.txt")
