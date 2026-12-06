from fastapi.testclient import TestClient
from src.main import app


def test_health_endpoint():
    with TestClient(app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"


def test_analyze_endpoint():
    with TestClient(app) as client:
        response = client.post("/api/v1/analyze", json={
            "transcript": "Your loan is guaranteed to be approved tomorrow."
        })
        assert response.status_code == 200
        assert response.json()["risk_level"] == "HIGH"


def test_call_ingestion_and_metrics(monkeypatch, tmp_path):
    monkeypatch.setenv("VOICEGUARD_DB", str(tmp_path / "test.db"))
    with TestClient(app) as client:
        response = client.post("/api/v1/calls", json={
            "agent_id": "test-agent",
            "transcript": "Your loan is guaranteed to be approved tomorrow."
        })
        assert response.status_code == 200
        assert response.json()["violation_detected"] is True
        metrics = client.get("/api/v1/metrics").json()
        assert metrics["total_calls"] >= 1
        assert metrics["flagged_calls"] >= 1


def test_invalid_limit_rejected():
    with TestClient(app) as client:
        assert client.get("/api/v1/calls?limit=5001").status_code == 400
