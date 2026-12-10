"""Open a web page in the installed Chrome and report what came back.

A test of whether a site serves its pages to a browser a script drives:
`uv run python scripts/get_page.py <url>`. Without a URL it opens CBO's
estimate of the Tribal Warrant Fairness Act.
The window is visible, and nothing about the browser is disguised.
"""

import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

DEFAULT_URL = "https://www.cbo.gov/publication/62906"
SAVED = Path("page.html")
SETTLE_MS = 4000


def get_page(url: str) -> None:
    """Open the page, print its status, title and table count, and save its HTML.

    Args:
        url: The page to open.
    """
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome", headless=False)
        page = browser.new_page()
        response = page.goto(url, wait_until="domcontentloaded")
        # Time for a page that builds itself with scripts to finish.
        page.wait_for_timeout(SETTLE_MS)
        status = response.status if response else None
        tables = page.locator("table")
        html = page.content()
        print(f"status: {status}")
        print(f"title:  {page.title()}")
        print(f"tables: {tables.count()}")
        SAVED.write_text(html, encoding="utf-8")
        print(f"saved:  {SAVED.resolve()} ({len(html):,} characters)")
        browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", nargs="?", default=DEFAULT_URL)
    args = parser.parse_args()
    get_page(args.url)
