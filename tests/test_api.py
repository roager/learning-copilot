from datetime import date
from unittest.mock import patch

from fastapi.testclient import TestClient

from src import tools
from src.api import app

client = TestClient(app)

PINNED_TODAY = date(2026, 8, 19)


def test_analyze_training_information_security_success(monkeypatch):
    monkeypatch.setattr(tools, "_today", lambda: PINNED_TODAY)

    response = client.post(
        "/tools/analyze-training", json={"course_name": "Information Security"}
    )

    assert response.status_code == 200
    assert response.json() == {
        "course": "Information Security",
        "assigned": 40,
        "completed": 31,
        "pending": 9,
        "completion_rate": 77.5,
        "highest_pending_department": "Sales",
        "due_date": "2026-08-22",
        "days_until_due": 3,
    }


def test_analyze_training_serializes_negative_days_until_due(monkeypatch):
    monkeypatch.setattr(tools, "_today", lambda: date(2026, 9, 1))

    response = client.post(
        "/tools/analyze-training", json={"course_name": "Information Security"}
    )

    assert response.status_code == 200
    assert response.json()["days_until_due"] == -10


def test_analyze_training_request_exposes_no_date_override():
    """Requirement guard: the agent must not be able to supply its own date.

    /openapi.json is consumed by the LearningComplianceTool, so the request
    schema must accept course_name and nothing date-like.
    """
    schema = client.get("/openapi.json").json()
    request_ref = schema["paths"]["/tools/analyze-training"]["post"]["requestBody"][
        "content"
    ]["application/json"]["schema"]["$ref"]
    model = schema["components"]["schemas"][request_ref.rsplit("/", 1)[-1]]

    assert set(model["properties"]) == {"course_name"}
    forbidden = ("today", "date", "now", "current")
    assert not [
        prop
        for prop in model["properties"]
        if any(word in prop.lower() for word in forbidden)
    ]


def test_analyze_training_response_allows_null_highest_pending_department():
    """A 100%-completed course has no pending department; the model must allow None."""
    payload = {
        "course": "Fully Completed Course",
        "assigned": 10,
        "completed": 10,
        "pending": 0,
        "completion_rate": 100.0,
        "highest_pending_department": None,
        "due_date": "2026-12-31",
        "days_until_due": 134,
    }

    with patch("src.api.analyze_training_data", return_value=payload):
        response = client.post(
            "/tools/analyze-training", json={"course_name": "Fully Completed Course"}
        )

    assert response.status_code == 200
    assert response.json()["highest_pending_department"] is None


def test_analyze_training_unknown_course_returns_404():
    response = client.post(
        "/tools/analyze-training", json={"course_name": "Nonexistent Course"}
    )

    assert response.status_code == 404
    assert "Nonexistent Course" in response.json()["detail"]


def test_agent_ask_returns_agent_answer():
    """src.api.ask is patched, so no Azure credential or network call occurs."""
    with patch("src.api.ask", return_value="Compliance is at 77.5%.") as mock_ask:
        response = client.post(
            "/agent/ask",
            json={
                "message": (
                    "Analyze Information Security training compliance "
                    "according to company policy."
                )
            },
        )

    assert response.status_code == 200
    assert response.json() == {"answer": "Compliance is at 77.5%."}
    mock_ask.assert_called_once_with(
        "Analyze Information Security training compliance according to company policy."
    )


def test_agent_ask_returns_503_when_client_not_configured():
    with patch("src.api.ask", side_effect=RuntimeError("Missing FOUNDRY_AGENT_ENDPOINT")):
        response = client.post("/agent/ask", json={"message": "hello"})

    assert response.status_code == 503
    assert "FOUNDRY_AGENT_ENDPOINT" in response.json()["detail"]


def test_agent_ask_is_hidden_from_openapi_schema():
    """Foundry's LearningComplianceTool consumes /openapi.json; /agent/ask must
    stay out of it so the agent cannot recursively call itself."""
    paths = client.get("/openapi.json").json()["paths"]

    assert "/tools/analyze-training" in paths
    assert "/agent/ask" not in paths
