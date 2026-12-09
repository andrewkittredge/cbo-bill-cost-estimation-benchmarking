from dataclasses import dataclass, field


@dataclass
class FakeContext:
    """Stands in for the MCP request a tool is called with: only its headers."""

    headers: dict[str, str] = field(default_factory=dict[str, str])
