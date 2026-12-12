import pytest
from fastapi.testclient import TestClient


def test_hello(client: TestClient):
    response = client.get("/")

    assert response.status_code == 200
    assert response.text == "Hello, World!"


def test_health(client: TestClient):
    response = client.get("/health")

    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"now", "server_name"}


def test_increment_defaults_to_one(client: TestClient):
    assert client.get("/increment/5").json() == {"count": 6}


def test_increment_with_query(client: TestClient):
    assert client.get("/increment/5?by=10").json() == {"count": 15}


def test_increment_rejects_non_integer(client: TestClient):
    response = client.get("/increment/asdf")

    assert response.status_code == 422


def test_create_candidate(client: TestClient):
    response = client.post("/candidates", json={"email": "alan@example.com", "yoe": 3})

    assert response.status_code == 201
    assert response.headers["X-Module"] == "candidates"
    assert response.json() == {
        "email": "alan@example.com",
        "yoe": 3,
        "label": "alan@example.com (3 years)",
    }


@pytest.mark.parametrize(
    "payload",
    [
        {"email": "not-an-email", "yoe": 3},
        {"email": "alan@example.com", "yoe": 51},
        {"email": "alan@example.com", "yoe": -1},
        {"email": "alan@example.com"},
    ],
)
def test_create_candidate_validation_fails_with_422(client: TestClient, payload: dict):
    response = client.post("/candidates", json=payload)

    assert response.status_code == 422


def test_create_candidate_with_taken_email_is_409(client: TestClient):
    response = client.post("/candidates", json={"email": "ada@example.com", "yoe": 5})

    assert response.status_code == 409
    assert response.headers["X-Module"] == "candidates"
    assert response.json() == {"error": "Email is already taken."}


def test_openapi_lists_routes(client: TestClient):
    schema = client.get("/openapi.json").json()

    assert {"/", "/health", "/increment/{count}", "/candidates"} <= set(schema["paths"])
    assert "Candidate" in schema["components"]["schemas"]


def test_invalid_candidate_reports_each_field_once(client: TestClient):
    response = client.post("/candidates", json={"email": "bad", "yoe": -1})

    assert response.status_code == 422
    locations = [tuple(error["loc"]) for error in response.json()["detail"]]
    assert locations.count(("body", "email")) == 1
    assert locations.count(("body", "yoe")) == 1
    assert len(locations) == 2
