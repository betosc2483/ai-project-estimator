# ============================================================
# AI Project Estimator - Estimation Tests
# ============================================================
# Tests deterministic calculations and mathematical validation.
#
# No external API calls are required.
# ============================================================

from decimal import Decimal

import pytest

from app.schemas.project_plan import ProjectPlan, TaskEstimate
from app.services.estimation_calculator import calculate_project_totals
from app.services.evaluation import evaluate_estimation


# ============================================================
# Test project fixture
# ============================================================

@pytest.fixture
def project_plan():
    return ProjectPlan(
        title="CRM Test",
        summary="CRM development test",
        tasks=[
            TaskEstimate(
                name="Backend",
                description="API development",
                hours=60,
            ),
            TaskEstimate(
                name="Frontend",
                description="UI development",
                hours=40,
            ),
        ],
        recommended_team=["Developer"],
        risks=["Scope changes"],
        assumptions=["Requirements confirmed"],
    )


# ============================================================
# Calculation engine tests
# ============================================================

def test_project_totals():
    totals = calculate_project_totals([60, 40])

    assert totals["base_hours"] == 100
    assert totals["contingency_hours"] == Decimal("10")
    assert totals["total_hours"] == Decimal("110")
    assert totals["total_cost_eur"] == Decimal("5500.00")


def test_individual_task_costs():
    totals = calculate_project_totals([60, 40])

    assert totals["task_costs_eur"] == [
        Decimal("3000.00"),
        Decimal("2000.00"),
    ]


def test_invalid_task_hours():
    with pytest.raises(ValueError):
        calculate_project_totals([-10, 40])


# ============================================================
# Evaluation engine tests
# ============================================================

def test_mathematical_validation(project_plan):
    totals = calculate_project_totals([60, 40])

    result = evaluate_estimation(project_plan, totals)

    assert result["passed"] is True
    assert result["accuracy_score"] == 100
    assert result["passed_checks"] == 7


def test_incorrect_project_cost(project_plan):
    totals = calculate_project_totals([60, 40])

    # Simulate an incorrect financial calculation
    totals["total_cost_eur"] = Decimal("9999.00")

    result = evaluate_estimation(project_plan, totals)

    assert result["passed"] is False
    assert result["checks"]["total_cost"] is False
