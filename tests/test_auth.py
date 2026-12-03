from datetime import datetime, timedelta, timezone

import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from core.config import settings
from models.user import User
from security import DecodeAccessToken


def test_login_success(
    client: TestClient,
    created_user: User,
    user_password: str,
) -> None:
    response = client.post(
        "/auth/login",
        json={"email": created_user.email, "password": user_password},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["token_type"] == "bearer"
    assert isinstance(data["access_token"], str)
    payload = DecodeAccessToken(data["access_token"])
    assert payload["sub"] == str(created_user.id)


def test_login_wrong_password(
    client: TestClient,
    created_user: User,
) -> None:
    response = client.post(
        "/auth/login",
        json={"email": created_user.email, "password": "WrongPassword123!"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password"


def test_login_nonexistent_email(client: TestClient) -> None:
    response = client.post(
        "/auth/login",
        json={"email": "nobody@example.com", "password": "Secret123!"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password"


@pytest.mark.parametrize(
    "payload",
    [
        {"email": "not-an-email", "password": "Secret123!"},
        {"email": "test@example.com"},
        {"password": "Secret123!"},
        {},
    ],
)
def test_login_validation_error(client: TestClient, payload: dict) -> None:
    response = client.post("/auth/login", json=payload)

    assert response.status_code == 422


def test_get_me_success(
    client: TestClient,
    created_user: User,
    auth_headers: dict[str, str],
) -> None:
    response = client.get("/auth/me", headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == created_user.id
    assert data["name"] == created_user.name
    assert data["email"] == created_user.email
    assert "created_at" in data
    assert "password" not in data


def test_get_me_without_token(client: TestClient) -> None:
    response = client.get("/auth/me")

    assert response.status_code == 401


def test_get_me_invalid_token(client: TestClient) -> None:
    response = client.get(
        "/auth/me",
        headers={"Authorization": "Bearer invalid.jwt.token"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Token is invalid or expired"


def test_get_me_expired_token(
    client: TestClient,
    created_user: User,
) -> None:
    past = datetime.now(timezone.utc) - timedelta(minutes=5)
    expired_token = jwt.encode(
        {
            "sub": str(created_user.id),
            "iat": past - timedelta(minutes=30),
            "exp": past,
            "type": "access",
        },
        settings.jwt_secret,
        algorithm="HS256",
    )

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {expired_token}"},
    )

    assert response.status_code == 401


def test_get_me_wrong_token_type(
    client: TestClient,
    created_user: User,
) -> None:
    now = datetime.now(timezone.utc)
    refresh_token = jwt.encode(
        {
            "sub": str(created_user.id),
            "iat": now,
            "exp": now + timedelta(minutes=30),
            "type": "refresh",
        },
        settings.jwt_secret,
        algorithm="HS256",
    )

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {refresh_token}"},
    )

    assert response.status_code == 401


def test_get_me_deleted_user_token(
    client: TestClient,
    db_session: Session,
    created_user: User,
    auth_headers: dict[str, str],
) -> None:
    db_session.delete(created_user)
    db_session.commit()

    response = client.get("/auth/me", headers=auth_headers)

    assert response.status_code == 401
