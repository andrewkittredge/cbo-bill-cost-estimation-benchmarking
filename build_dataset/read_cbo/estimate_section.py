import re

# The estimate in the page's Markdown: what follows the list under the first
# "On This Page" heading (blank lines and list items are passed over), up to
# the heading of the page's next section. On cbo.gov that is the div with the
# id `estimate`; the fetch's Markdown has no ids, only these headings.
ESTIMATE = re.compile(
    r"""
    ^\#\#\ On\ This\ Page\n
    (?:[ \t]*(?:[-*+]\ [^\n]*)?\n)*
    (?P<estimate>.*?)
    ^\#\#\ (?:Data\ and\ Supplemental\ Information|Legislative\ Information)$
    """,
    re.MULTILINE | re.DOTALL | re.VERBOSE,
)


def estimate_section(page: str) -> str | None:
    """The estimate itself in the page of a CBO cost estimate.

    Args:
        page: The whole page, as the API's web fetch returned it: Markdown,
            under a header of the page's metadata.

    Returns:
        The page's section "Estimate" (its At a Glance box and the text of
        the estimate), without the site's menus, the page's header and the
        sections after it (the data, the legislative information, related
        publications, the footer). None if the page is not laid out so.
    """
    found = ESTIMATE.search(page)
    if found is None:
        return None
    section = found.group("estimate")
    return section.strip()
