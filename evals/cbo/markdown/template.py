from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined, Template

from evals.cbo.markdown.amount_text import amount_text
from evals.cbo.markdown.cell import cell


def template(path: Path) -> Template:
    """Load a Jinja template that writes markdown.

    Its filters: `amount` writes an amount as a cost estimate's tables do,
    and `cell` makes a text safe for a table's cell.

    Args:
        path: The template's file.

    Returns:
        The template. Rendering it with a name it uses left out raises
        `jinja2.UndefinedError`.
    """
    loader = FileSystemLoader(path.parent)
    environment = Environment(
        loader=loader,
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
        autoescape=False,
    )
    environment.filters["amount"] = amount_text
    environment.filters["cell"] = cell
    return environment.get_template(path.name)
