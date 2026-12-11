from collections.abc import Sequence
from urllib.parse import urlsplit


def may_fetch(url: str, blocked_domains: Sequence[str]) -> bool:
    """Whether the agent's own fetch tool may request a URL.

    Args:
        url: The URL about to be requested, or the one a request ended at.
        blocked_domains: The sites that may not be fetched, as domains
            ('example.com') or domains with a path ('example.com/reports').

    Returns:
        False for a page of a blocked site (its subdomains included, and
        under its path if it names one) and for anything that is not a web
        address (a file on this machine), True for any other.
    """
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https"):
        return False
    host = parts.hostname or ""
    page_path = parts.path or "/"
    for site in blocked_domains:
        domain, _, site_path = site.partition("/")
        on_site = host == domain or host.endswith("." + domain)
        if on_site and page_path.startswith("/" + site_path):
            return False
    return True
