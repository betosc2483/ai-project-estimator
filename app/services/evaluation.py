# ============================================================
# AI Project Estimator - Evaluation Engine
# ============================================================
# Evaluates mathematical accuracy and estimation consistency.
#
# Main responsibilities:
# - Verify base project hours.
# - Verify contingency calculations.
# - Verify individual task costs.
# - Verify project financial totals.
# - Generate mathematical evaluation scores.
# - Compare project effort between estimations.
# - Measure estimation variation percentages.
#
# No additional LLM calls are required.
# All evaluations are performed locally using Python.
# ============================================================

from decimal import Decimal

from app.schemas.project_plan import ProjectPlan


# ============================================================
# Mathematical accuracy evaluation
# ============================================================

def evaluate_estimation(
    plan: ProjectPlan,
    totals: dict,
    contingency_percent: Decimal = Decimal("10"),
) -> dict:

    # Establish expected calculation values
    expected_base_hours = sum(
        task.hours for task in plan.tasks
    )

    hourly_rate = totals["hourly_rate"]

    # Calculate expected contingency
    expected_contingency = (
        Decimal(expected_base_hours)
        * contingency_percent / 100
    )

    # Calculate expected individual task costs
    expected_task_costs = [
        (Decimal(task.hours) * hourly_rate).quantize(
            Decimal("0.01")
        )
        for task in plan.tasks
    ]

    # Perform mathematical consistency checks
    checks = {
        "base_hours": (
            totals["base_hours"] == expected_base_hours
        ),
        "contingency_hours": (
            totals["contingency_hours"] == expected_contingency
        ),
        "total_hours": (
            totals["total_hours"]
            == expected_base_hours + expected_contingency
        ),
        "task_costs": (
            totals["task_costs_eur"] == expected_task_costs
        ),
        "base_cost": (
            totals["base_cost_eur"] == sum(expected_task_costs)
        ),
        "contingency_cost": (
            totals["contingency_cost_eur"]
            == (expected_contingency * hourly_rate).quantize(
                Decimal("0.01")
            )
        ),
        "total_cost": (
            totals["total_cost_eur"]
            == totals["base_cost_eur"]
            + totals["contingency_cost_eur"]
        ),
    }

    # Calculate mathematical evaluation score
    passed_checks = sum(checks.values())
    total_checks = len(checks)

    accuracy_score = round(
        passed_checks / total_checks * 100, 2
    )

    # Return structured evaluation results
    return {
        "checks": checks,
        "passed_checks": passed_checks,
        "total_checks": total_checks,
        "accuracy_score": accuracy_score,
        "passed": all(checks.values()),
    }


# ============================================================
# Estimation consistency evaluation
# ============================================================

def compare_estimations(
    previous_hours: int,
    current_hours: int,
) -> dict:

    # Validate comparison inputs
    if previous_hours <= 0 or current_hours <= 0:
        raise ValueError("Invalid estimation hours.")

    # Calculate absolute effort difference
    hours_difference = current_hours - previous_hours

    # Calculate percentage variation from previous estimation
    variation_percent = round(
        abs(hours_difference) / previous_hours * 100,
        2,
    )

    # Return structured consistency comparison results
    return {
        "previous_hours": previous_hours,
        "current_hours": current_hours,
        "hours_difference": hours_difference,
        "variation_percent": variation_percent,
    }
