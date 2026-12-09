from pydantic import BaseModel


class Variable(BaseModel):
    """One variable of a proposed formula."""

    name: str
    description: str
    unit: str
