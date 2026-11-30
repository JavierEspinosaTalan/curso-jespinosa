"""Pydantic models of the requests module."""

from typing import Literal

from pydantic import BaseModel, StrictStr

RequestStatus = Literal["open", "in_progress", "closed"]


class CreateRequestBody(BaseModel):
    """Input of POST /requests."""

    title: StrictStr
    description: StrictStr = ""


class ServiceRequest(BaseModel):
    """A stored request, also returned by the API."""

    id: str
    title: str
    description: str
    status: RequestStatus
    created_at: str
