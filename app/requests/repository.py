"""In-memory storage of requests."""

from app.requests.models import ServiceRequest


class RequestRepository:
    def __init__(self) -> None:
        self._items: dict[str, ServiceRequest] = {}

    def add(self, item: ServiceRequest) -> None:
        self._items[item.id] = item

    def all(self) -> list[ServiceRequest]:
        return list(self._items.values())

    def clear(self) -> None:
        self._items.clear()


request_repository = RequestRepository()
