
# ============================================================
# AI Project Estimator - Form API Integration Tests
# ============================================================
# Tests the complete estimation pipeline without external
# LLM API calls.
# ============================================================

import json
from unittest.mock import AsyncMock

from fastapi.testclient import TestClient

from app.main import app
from app.routers import estimations


client = TestClient(app)


# ============================================================
# Reference request and simulated LLM response
# ============================================================

REQUEST_PAYLOAD = {
    "description": "Develop a CRM for 200 employees.",
    "project_type": "web_saas",
    "detail_level": "summary",
    "output_format": "phases_table",
}


MOCK_PROJECT_PLAN = {
    "title": "CRM Project",
    "summary": "CRM development estimation.",
    "phases": [
        {
            "name": "Design",
            "duration_weeks": 2,
            "tasks": [
                {
                    "name": "Requirements",
                    "description": "Gather requirements.",
                    "hours": 50,
                }
            ],
            "assumptions": [],
        },
        {
            "name": "Development",
            "duration_weeks": 4,
            "tasks": [
                {
                    "name": "Backend",
                    "description": "Develop backend.",
                    "hours": 60,
                },
                {
                    "name": "Frontend",
                    "description": "Develop frontend.",
                    "hours": 40,
                },
            ],
            "assumptions": [],
        },
    ],
    "recommended_team": ["Software Developer"],
    "risks": ["Scope changes"],
    "assumptions": ["Standard web architecture"],
    "missing_information": ["Integration requirements"],
}


MOCK_METRICS = {
    "provider": "anthropic",
    "model": "claude-haiku-4-5-20251001",
    "message_id": "msg_test",
    "input_tokens": 600,
    "output_tokens": 400,
    "total_tokens": 1000,
    "latency_ms": 5000.0,
    "first_token_ms": 750.0,
    "cost_usd": 0.0026,
    "stop_reason": "end_turn",
}


# ============================================================
# Structured estimation integration
# ============================================================

def test_structured_estimation_endpoint(monkeypatch):

    async def mock_generation(
        system_prompt,
        user_prompt,
        metrics=None,
        structured=False,
    ):

        assert structured is True
        assert "FormProjectPlan" in system_prompt
        assert REQUEST_PAYLOAD["description"] in user_prompt

        if metrics is not None:
            metrics.update(MOCK_METRICS)

        return json.dumps(MOCK_PROJECT_PLAN)

    monkeypatch.setattr(
        estimations,
        "generate_form_estimation",
        mock_generation,
    )

    response = client.post(
        "/estimate?structured=true",
        json=REQUEST_PAYLOAD,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["prompt_version"] == "v1"
    assert data["plan"]["title"] == "CRM Project"
    assert data["evaluation"]["passed"] is True
    assert data["evaluation"]["passed_checks"] == 7
    assert data["metrics"]["total_tokens"] == 1000
    assert data["metrics"]["first_token_ms"] == 750.0
    assert "€8,250.00" in data["text"]
    assert "Deterministic Python calculations" in data["text"]


# ============================================================
# Standard estimation compatibility
# ============================================================

def test_standard_estimation_endpoint(monkeypatch):

    async def mock_generation(
        system_prompt,
        user_prompt,
        metrics=None,
        structured=False,
    ):

        assert structured is False

        if metrics is not None:
            metrics.update(MOCK_METRICS)

        return "Standard CRM estimation."

    monkeypatch.setattr(
        estimations,
        "generate_form_estimation",
        mock_generation,
    )

    response = client.post(
        "/estimate?structured=false",
        json=REQUEST_PAYLOAD,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["text"] == "Standard CRM estimation."
    assert data["prompt_version"] == "v1"
    assert data["plan"] is None
    assert data["evaluation"] is None


# ============================================================
# Invalid input validation
# ============================================================

def test_invalid_project_type_rejects_request(monkeypatch):

    mock_llm = AsyncMock()

    monkeypatch.setattr(
        estimations,
        "generate_form_estimation",
        mock_llm,
    )

    payload = {
        **REQUEST_PAYLOAD,
        "project_type": "geology",
    }

    response = client.post(
        "/estimate?structured=true",
        json=payload,
    )

    assert response.status_code == 422

    mock_llm.assert_not_called()


# ============================================================
# Invalid LLM output validation
# ============================================================

def test_invalid_structured_output(monkeypatch):

    mock_llm = AsyncMock(
        return_value='{"invalid": "project plan"}'
    )

    monkeypatch.setattr(
        estimations,
        "generate_form_estimation",
        mock_llm,
    )

    response = client.post(
        "/estimate?structured=true",
        json=REQUEST_PAYLOAD,
    )

    assert response.status_code == 502
    assert response.json()["detail"] == (
        "Estimation generation or validation failed."
    )


# ============================================================
# Presentation without additional LLM calls
# ============================================================

def test_render_estimation_without_llm(monkeypatch):

    mock_llm = AsyncMock()

    monkeypatch.setattr(
        estimations,
        "generate_form_estimation",
        mock_llm,
    )

    # Render the same project using two presentations
    summary_response = client.post(
        "/estimate/render",
        json={
            "plan": MOCK_PROJECT_PLAN,
            "detail_level": "summary",
            "output_format": "phases_table",
        },
    )

    detailed_response = client.post(
        "/estimate/render",
        json={
            "plan": MOCK_PROJECT_PLAN,
            "detail_level": "detailed",
            "output_format": "narrative",
        },
    )

    assert summary_response.status_code == 200
    assert detailed_response.status_code == 200

    summary = summary_response.json()["text"]
    detailed = detailed_response.json()["text"]

    # Verify presentation differences
    assert "| Phase |" in summary
    assert "| Phase |" not in detailed
    assert summary != detailed

    # Verify financial consistency
    assert "Base hours: **150**" in summary
    assert "Base hours: **150**" in detailed

    assert "€8,250.00" in summary
    assert "€8,250.00" in detailed

    # Verify that no LLM calls were made
    mock_llm.assert_not_called()
