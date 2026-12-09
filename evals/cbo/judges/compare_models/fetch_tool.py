from typing import Any

# Claude's one tool: it may fetch from CBO's site only, the estimate's page
# and the PDF it links to, with one fetch to spare.
FETCH_TOOL: dict[str, Any] = {
    "type": "web_fetch_20260209",
    "name": "web_fetch",
    "max_uses": 3,
    "allowed_domains": ["cbo.gov"],
}
