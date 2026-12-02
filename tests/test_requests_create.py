"""Tests for H1: create a request (POST /requests)."""

from collections.abc import Iterator
from datetime import datetime

import pytest
from fastapi.testclient import TestClient
from httpx2 import Response

from app.requests.repository import request_repository


@pytest.fixture(autouse=True)
def empty_repository() -> Iterator[None]:
    request_repository.clear()
    yield
    request_repository.clear()


def assert_error_body(response: Response, status_code: int = 400) -> None:
    assert response.status_code == status_code
    body = response.json()
    assert isinstance(body, dict)
    assert isinstance(body.get("error"), str)
    assert body["error"].strip() != ""


def test_c1_creates_request_with_valid_body(client: TestClient) -> None:
    response = client.post("/requests", json={"title": "Laptop", "description": "Need a laptop"})

    assert response.status_code == 201
    body = response.json()
    assert set(body) >= {"id", "title", "description", "status", "created_at"}
    assert body["title"] == "Laptop"
    assert body["description"] == "Need a laptop"
    assert body["status"] == "open"
    assert isinstance(body["id"], str)
    assert body["id"] != ""
    assert isinstance(body["created_at"], str)
    datetime.fromisoformat(body["created_at"])


def test_c2_repository_keeps_created_request(client: TestClient) -> None:
    other = client.post("/requests", json={"title": "Other", "description": "x"}).json()
    created = client.post("/requests", json={"title": "Access", "description": "To CRM"}).json()

    stored = {item.id: item.model_dump() for item in request_repository.all()}

    assert len(stored) == 2
    assert stored[created["id"]] == created
    assert stored[other["id"]] == other


def test_c2_repository_is_empty_when_nothing_was_created() -> None:
    assert request_repository.all() == []


@pytest.mark.parametrize("payload", [{}, {"description": "No title"}, {"title": ""}])
def test_c3_rejects_missing_or_empty_title(client: TestClient, payload: dict[str, str]) -> None:
    response = client.post("/requests", json=payload)

    assert_error_body(response)
    assert request_repository.all() == []


@pytest.mark.parametrize("title", [" ", "     ", "\t \n"])
def test_c3_rejects_whitespace_only_title(client: TestClient, title: str) -> None:
    response = client.post("/requests", json={"title": title, "description": "x"})

    assert_error_body(response)
    assert request_repository.all() == []


def test_c3_trims_outer_spaces_and_keeps_case(client: TestClient) -> None:
    response = client.post("/requests", json={"title": "  New LaPtop  ", "description": "x"})

    assert response.status_code == 201
    assert response.json()["title"] == "New LaPtop"
    assert [item.title for item in request_repository.all()] == ["New LaPtop"]


def test_c4_accepts_title_of_exactly_100_characters(client: TestClient) -> None:
    title = "a" * 100

    response = client.post("/requests", json={"title": title})

    assert response.status_code == 201
    assert response.json()["title"] == title


def test_c4_rejects_title_of_101_characters(client: TestClient) -> None:
    response = client.post("/requests", json={"title": "a" * 101})

    assert_error_body(response)
    assert request_repository.all() == []


def test_c4_accepts_100_characters_after_trimming_spaces(client: TestClient) -> None:
    core = "b" * 100

    response = client.post("/requests", json={"title": f"  {core}  "})

    assert response.status_code == 201
    assert response.json()["title"] == core


def test_c4_rejects_101_characters_after_trimming_spaces(client: TestClient) -> None:
    response = client.post("/requests", json={"title": f"  {'b' * 101}  "})

    assert_error_body(response)


def test_c5_defaults_description_to_empty_string_when_omitted(client: TestClient) -> None:
    response = client.post("/requests", json={"title": "No description"})

    assert response.status_code == 201
    assert response.json()["description"] == ""


def test_c5_accepts_empty_description(client: TestClient) -> None:
    response = client.post("/requests", json={"title": "Empty", "description": ""})

    assert response.status_code == 201
    assert response.json()["description"] == ""


def test_c5_keeps_provided_description_unchanged(client: TestClient) -> None:
    description = "  Line one\nLine two  "

    response = client.post("/requests", json={"title": "With text", "description": description})

    assert response.status_code == 201
    assert response.json()["description"] == description


def test_c6_rejects_malformed_json(client: TestClient) -> None:
    response = client.post(
        "/requests",
        content='{"title": "Broken"',
        headers={"Content-Type": "application/json"},
    )

    assert_error_body(response)


@pytest.mark.parametrize("payload", ["[]", '"text"', "42", "null", '["title"]'])
def test_c6_rejects_body_that_is_not_an_object(client: TestClient, payload: str) -> None:
    response = client.post(
        "/requests",
        content=payload,
        headers={"Content-Type": "application/json"},
    )

    assert_error_body(response)


@pytest.mark.parametrize("title", [123, True, None, ["a"], {"a": "b"}, 1.5])
def test_c6_rejects_wrong_type_for_title(client: TestClient, title: object) -> None:
    response = client.post("/requests", json={"title": title, "description": "x"})

    assert_error_body(response)
    assert request_repository.all() == []


@pytest.mark.parametrize("description", [123, True, None, ["a"], {"a": "b"}, 1.5])
def test_c6_rejects_wrong_type_for_description(client: TestClient, description: object) -> None:
    response = client.post("/requests", json={"title": "Valid", "description": description})

    assert_error_body(response)
    assert request_repository.all() == []


def test_c7_accepts_two_requests_with_same_title(client: TestClient) -> None:
    first = client.post("/requests", json={"title": "Same", "description": "one"})
    second = client.post("/requests", json={"title": "Same", "description": "two"})

    assert first.status_code == 201
    assert second.status_code == 201
    first_body = first.json()
    second_body = second.json()
    assert first_body["id"] != second_body["id"]

    stored = {item.id: item for item in request_repository.all()}
    assert len(stored) == 2
    assert stored[first_body["id"]].description == "one"
    assert stored[second_body["id"]].description == "two"
