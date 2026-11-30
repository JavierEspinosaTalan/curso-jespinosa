"""HTTP routes of the requests module."""

from fastapi import APIRouter, status

from app.requests import service
from app.requests.models import CreateRequestBody, ServiceRequest

router = APIRouter(prefix="/requests", tags=["requests"])


@router.post("", status_code=status.HTTP_201_CREATED)
def create_request(body: CreateRequestBody) -> ServiceRequest:
    return service.create_request(body.title, body.description)
