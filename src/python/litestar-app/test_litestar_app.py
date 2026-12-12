import pytest
from litestar.testing import TestClient


def test_hello(client: TestClient):
    response = client.get("/app")

    assert response.status_code == 200
    assert response.text == "Hello, World!"
    assert response.headers["X-Server"] == "litestar"


def test_increment_defaults_to_one(client: TestClient):
    assert client.get("/app/increment/5").json() == {"count": 6}


def test_increment_with_query(client: TestClient):
    assert client.get("/app/increment/5?by=10").json() == {"count": 15}


def test_increment_rejects_non_integer(client: TestClient):
    response = client.get("/app/increment/asdf")

    assert response.status_code == 404


def test_guard_blocks_non_admin(client: TestClient):
    assert client.get("/app/admin").status_code == 401


def test_guard_allows_admin(client: TestClient):
    response = client.get("/app/admin", headers={"X-Role": "admin"})

    assert response.status_code == 200
    assert response.json() == {"message": "Welcome, admin"}


def test_create_candidate(client: TestClient):
    payload = {"email": "alan@example.com", "yoe": 3}
    response = client.post("/app/candidates", json=payload)

    assert response.status_code == 201
    assert response.json() == {"email": "alan@example.com", "yoe": 3}


@pytest.mark.parametrize(
    "payload",
    [
        {"email": "not-an-email", "yoe": 3},
        {"email": "alan@example.com", "yoe": 51},
        {"email": "alan@example.com"},
    ],
)
def test_create_candidate_validation_fails_with_400(client: TestClient, payload: dict):
    response = client.post("/app/candidates", json=payload)

    assert response.status_code == 400


def test_openapi_lists_routes(client: TestClient):
    schema = client.get("/schema/openapi.json").json()

    assert {"/app", "/app/increment/{count}", "/app/candidates"} <= set(schema["paths"])


def test_scalar_ui_is_served(client: TestClient):
    response = client.get("/schema/scalar")

    assert response.status_code == 200
    assert "scalar" in response.text.lower()
