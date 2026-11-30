"""Business rules of the requests module."""

from datetime import UTC, datetime
from uuid import uuid4

from app.errors import AppError
from app.requests.models import ServiceRequest
from app.requests.repository import RequestRepository, request_repository

MAX_TITLE_LENGTH = 100


def _clean_title(title: str) -> str:
    cleaned = title.strip()
    if not cleaned:
        raise AppError(400, "title must not be empty")
    if len(cleaned) > MAX_TITLE_LENGTH:
        raise AppError(400, f"title must have at most {MAX_TITLE_LENGTH} characters")
    return cleaned


def create_request(
    title: str,
    description: str,
    repository: RequestRepository = request_repository,
) -> ServiceRequest:
    item = ServiceRequest(
        id=str(uuid4()),
        title=_clean_title(title),
        description=description,
        status="open",
        created_at=datetime.now(UTC).isoformat(),
    )
    repository.add(item)
    return item
