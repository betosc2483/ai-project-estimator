
# ============================================================
# AI Project Estimator - Core API Tests
# ============================================================

from unittest.mock import AsyncMock

from fastapi.testclient import TestClient

from app.main import app
from app.routers import estimations


client = TestClient(app)


# ============================================================
# Health endpoint
# ============================================================

def test_health():

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


# ============================================================
# Description length validation
# ============================================================

def test_short_description(monkeypatch):

    mock_llm = AsyncMock()

    monkeypatch.setattr(
        estimations,
        "generate_form_estimation",
        mock_llm,
    )

    response = client.post(
        "/estimate",
        json={
            "description": "Build a CRM",
            "project_type": "web_saas",
            "detail_level": "summary",
            "output_format": "phases_table",
        },
    )

    assert response.status_code == 422

    mock_llm.assert_not_called()
