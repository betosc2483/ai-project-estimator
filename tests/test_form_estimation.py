
# ============================================================
# Structured form estimation tests
# ============================================================

from app.schemas.form_project_plan import FormProjectPlan
from app.services.form_estimation import calculate_form_estimation


def test_form_estimation_calculates_all_phases():

    plan = FormProjectPlan(
        title="CRM Project",
        summary="CRM development estimation.",
        phases=[
            {
                "name": "Design",
                "duration_weeks": 2,
                "tasks": [
                    {
                        "name": "Requirements",
                        "description": "Gather requirements.",
                        "hours": 30,
                    },
                    {
                        "name": "Architecture",
                        "description": "Design architecture.",
                        "hours": 20,
                    },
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
        recommended_team=["Software Developer"],
        risks=[],
        assumptions=[],
        missing_information=[],
    )

    totals, evaluation = calculate_form_estimation(plan)

    assert totals["base_hours"] == 150
    assert totals["contingency_hours"] == 15
    assert totals["total_hours"] == 165
    assert totals["base_cost_eur"] == 7500
    assert totals["total_cost_eur"] == 8250
    assert evaluation["passed"] is True
    assert evaluation["passed_checks"] == 7
