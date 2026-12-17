from typing import Annotated

from pydantic import BaseModel, Field


class FetchArgs(BaseModel):
    """The arguments of the tool a `FetchPage` is given to Claude as.

    A model, not a JSON schema: LangChain checks a call against a model, and
    tells Claude what is wrong with one that does not fit it. It passes a call
    on unchecked where the arguments are a JSON schema, so one without a URL
    would end the run.
    """

    url: Annotated[str, Field(description="The page's URL.")]
