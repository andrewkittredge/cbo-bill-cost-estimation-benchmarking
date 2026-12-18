from collections.abc import Sequence


def block_url(url: str, blocked_domains: Sequence[str]) -> bool:
    """Whether the agent's own fetch tool must refuse a URL.

    Args:
        url: The URL about to be requested, or the one a request ended at.
        blocked_domains: The sites that may not be fetched, as domains
            ('example.com') or domains with a path ('example.com/reports').

    Returns:
        True for a URL with a blocked site anywhere in it: a page of the
        site or of its subdomains (under its path if it names one), and a
        page elsewhere whose address names the site (an archived copy of
        one of its pages, say). False for any other.
    """
    return any(blocked_domain in url for blocked_domain in blocked_domains)
