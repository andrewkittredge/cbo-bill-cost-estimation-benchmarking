from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined, Template

from agent.subagents.step_4_writer.amount_text import amount_text


def template(path: Path) -> Template:
    """Load a Jinja template that writes markdown.

    Its filter `amount` writes an amount as a cost estimate's tables do.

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
    )
    environment.filters["amount"] = amount_text
    return environment.get_template(path.name)
