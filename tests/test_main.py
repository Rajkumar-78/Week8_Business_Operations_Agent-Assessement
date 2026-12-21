from fastapi.testclient import TestClient
from app.main import app

def test_home_page():
    with TestClient(app) as client:
        response = client.get("/")
        assert response.status_code == 200

def test_pending_actions_and_approval():
    with TestClient(app) as client:
        response = client.post("/runs", json={
            "goal": "Send an email to finance@example.com with the March sales report",
            "user_id": "api-approval-test"
        })
        assert response.status_code == 200
        run_id = response.json()["run_id"]

        response = client.get("/pending-actions")
        assert response.status_code == 200
        assert len(response.json()) > 0

        action = next(
            item for item in response.json()
            if item["status"] == "PENDING"
        )

        response = client.post(
            f"/pending-actions/{action['id']}/approve"
        )
        assert response.status_code == 200
        assert response.json()["status"] == "APPROVED_EXECUTED"

        response = client.get(f"/runs/{run_id}")
        assert response.status_code == 200

def test_reject_pending_action():
    with TestClient(app) as client:
        response = client.post("/runs", json={
            "goal": "Send an email to finance@example.com with the March sales report",
            "user_id": "api-rejection-test"
        })
        assert response.status_code == 200

        actions = client.get("/pending-actions").json()
        action = next(
            item for item in actions
            if item["status"] == "PENDING"
        )

        response = client.post(
            f"/pending-actions/{action['id']}/reject"
        )
        assert response.status_code == 200
        assert response.json()["status"] == "REJECTED"

def test_missing_action_returns_404():
    with TestClient(app) as client:
        response = client.post("/pending-actions/999999/approve")
        assert response.status_code == 404

        response = client.post("/pending-actions/999999/reject")
        assert response.status_code == 404

def test_missing_run_returns_404():
    with TestClient(app) as client:
        response = client.get("/runs/missing-run-id")
        assert response.status_code == 404

def test_usage_endpoint():
    with TestClient(app) as client:
        response = client.get("/usage")
        assert response.status_code == 200
