from agent.models.record import Record


class TermRecord(Record):
    """The researcher subagent's answer: the record, and which variable it is for.

    The agent has several variables researched at once, so each answer names
    its own.
    """

    name: str
    """The name of the variable researched, exactly as it was given."""
