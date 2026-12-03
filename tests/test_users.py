import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from models.user import User
from security import VerifyPassword


def test_create_user_success(client: TestClient, db_session: Session) -> None:
    payload = {
        "name": "Alice Silva",
        "email": "alice@example.com",
        "password": "StrongPassword123",
    }

    response = client.post("/users", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["name"] == payload["name"]
    assert data["email"] == payload["email"]
    assert "id" in data

    saved_user = db_session.scalar(select(User).where(User.email == payload["email"]))
    assert saved_user is not None
    assert saved_user.password != payload["password"]
    valid, _ = VerifyPassword(payload["password"], saved_user.password)
    assert valid is True


@pytest.mark.parametrize(
    "payload",
    [
        {"name": "Al", "email": "alice@example.com", "password": "StrongPassword123"},
        {"name": "Alice", "email": "invalid-email", "password": "StrongPassword123"},
        {"name": "Alice", "email": "alice@example.com", "password": "short"},
        {},
    ],
)
def test_create_user_validation_error(client: TestClient, payload: dict) -> None:
    response = client.post("/users", json=payload)

    assert response.status_code == 422


def test_get_users_empty(client: TestClient) -> None:
    response = client.get("/users")

    assert response.status_code == 200
    assert response.json() == []


def test_get_users_list(client: TestClient, created_user: User) -> None:
    response = client.get("/users")

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["id"] == created_user.id
    assert data[0]["email"] == created_user.email


def test_get_user_by_id_success(client: TestClient, created_user: User) -> None:
    response = client.get(f"/users/{created_user.id}")

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == created_user.id
    assert data["name"] == created_user.name
    assert data["email"] == created_user.email


def test_get_user_by_id_not_found(client: TestClient) -> None:
    response = client.get("/users/9999")

    assert response.status_code == 404
    assert response.json() == {"message": "User not found"}


@pytest.mark.parametrize("invalid_id", [0, -1])
def test_get_user_by_id_invalid(client: TestClient, invalid_id: int) -> None:
    response = client.get(f"/users/{invalid_id}")

    assert response.status_code == 400
    assert response.json() == {"message": "Invalid user ID"}


def test_get_user_by_id_non_integer(client: TestClient) -> None:
    response = client.get("/users/abc")

    assert response.status_code == 422


def test_delete_user_success(
    client: TestClient,
    db_session: Session,
    created_user: User,
) -> None:
    response = client.delete(f"/users/{created_user.id}")

    assert response.status_code == 200
    assert response.json() == {"message": "User deleted successfully"}
    assert db_session.get(User, created_user.id) is None


def test_delete_user_not_found(client: TestClient) -> None:
    response = client.delete("/users/9999")

    assert response.status_code == 404
    assert response.json() == {"message": "User not found"}


@pytest.mark.parametrize("invalid_id", [0, -5])
def test_delete_user_invalid_id(client: TestClient, invalid_id: int) -> None:
    response = client.delete(f"/users/{invalid_id}")

    assert response.status_code == 400
    assert response.json() == {"message": "Invalid user ID"}
