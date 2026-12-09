from pydantic import BaseModel


class RationaleSource(BaseModel):
    """A page that backs the form of a proposed formula."""

    title: str
    url: str
