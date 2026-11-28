import uuid

from fastapi.testclient import TestClient

from backend.main import app
from backend.routes.auth import get_new_user
from backend.security import create_access_token

# No context manager: we don't want the lifespan (redis metrics) to start.
client = TestClient(app)


def _unknown_email() -> str:
    return f"{uuid.uuid4()}@example.com"


def test_login_with_unknown_user_is_unauthorized() -> None:
    response = client.post(
        "/auth/login", data={"username": _unknown_email(), "password": "pw"}
    )

    assert response.status_code == 401, response.text
    assert response.json()["detail"] == "Incorrect username or password"


def test_login_with_password_on_google_account_is_unauthorized() -> None:
    user = get_new_user(_unknown_email(), "en", google_sub="google-sub")
    user.save()

    response = client.post(
        "/auth/login", data={"username": user.email, "password": "pw"}
    )

    assert response.status_code == 401, response.text
    assert response.json()["detail"] == "Incorrect username or password"


def test_token_of_missing_user_is_not_found() -> None:
    token = create_access_token({"sub": _unknown_email()})

    response = client.get("/v1/user/", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 404, response.text
    assert response.json()["detail"] == "User not found"
