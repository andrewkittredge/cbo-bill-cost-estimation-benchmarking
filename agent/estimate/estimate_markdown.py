from agent.estimate.component_text import component_text
from agent.estimate.effects_table import effects_table
from agent.estimate.glance import Glance
from agent.estimate.glance_table import glance_table
from agent.models.cost_estimate import CostEstimate


def estimate_markdown(estimate: CostEstimate, glance: Glance) -> str:
    """Write a cost estimate as markdown, laid out as the Congressional Budget Office's are.

    Args:
        estimate: The estimate.
        glance: The figures of its At a Glance box (see `at_a_glance`).

    Returns:
        The bill and its version, At a Glance, the bill's summary, the
        assumptions, the table of budgetary effects, then each component's
        basis and inputs.
    """
    outline = estimate.outline
    box = glance_table(outline, glance)
    table = effects_table(estimate)
    by_name = {item.name: item for item in estimate.line_items}
    bases: list[str] = []
    for component in outline.components:
        item = by_name.get(component.name)
        bases.append(component_text(component, item))
    components = "\n\n".join(bases)
    return f"""\
# {outline.bill}

{outline.version}

## At a Glance

{box}

## Bill Summary

{outline.summary}

## Basis of Estimate

{outline.assumptions}

Table 1. Estimated Budgetary Effects of {outline.bill}

{table}

{components}
"""
