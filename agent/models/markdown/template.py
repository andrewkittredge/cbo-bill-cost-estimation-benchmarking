from pathlib import Path

from jinja2 import (
    Environment,
    FileSystemLoader,
    StrictUndefined,
    Template,
    select_autoescape,
)

from agent.models.markdown.amount_text import amount_text
from agent.models.markdown.rows import ROWS


def template(path: Path) -> Template:
    """Load a Jinja template that writes markdown, or HTML.

    Its filter `amount` writes an amount as a cost estimate's tables do, and
    its global `rows` is the rows of At a Glance (`ROWS`): each row's field
    and its label. In a template named `.html.jinja`, what it is given is
    escaped as HTML; in any other it is written as it is.

    Args:
        path: The template's file.

    Returns:
        The template. Rendering it with a name it uses left out raises
        `jinja2.UndefinedError`.
    """
    loader = FileSystemLoader(path.parent)
    autoescape = select_autoescape(enabled_extensions=["html.jinja"])
    environment = Environment(
        loader=loader,
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
        autoescape=autoescape,
    )
    environment.filters["amount"] = amount_text
    return environment.get_template(path.name, globals={"rows": ROWS})
