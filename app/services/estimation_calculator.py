# ============================================================
# AI Project Estimator - Calculation Engine
# ============================================================
# Performs deterministic financial and effort calculations.
#
# Main responsibilities:
# - Validate calculation inputs.
# - Calculate individual task costs.
# - Calculate total project effort.
# - Apply hourly rates and contingency percentages.
# - Calculate final project costs in EUR.
#
# The LLM estimates effort; Python performs the calculations.
# No LLM calls are required for these operations.
# ============================================================

from decimal import Decimal


# ============================================================
# Deterministic project estimation calculations
# ============================================================

def calculate_project_totals(
    task_hours: list[int],
    hourly_rate: Decimal = Decimal("50"),
    contingency_percent: Decimal = Decimal("10"),
) -> dict:

    # Validate calculation inputs
    if not task_hours or any(hours < 0 for hours in task_hours):
        raise ValueError("Invalid task hours.")

    if hourly_rate <= 0 or contingency_percent < 0:
        raise ValueError("Invalid pricing configuration.")

    # Calculate base project effort
    base_hours = sum(task_hours)

    # Calculate contingency and total effort
    contingency_hours = (
        Decimal(base_hours) * contingency_percent / 100
    )

    total_hours = Decimal(base_hours) + contingency_hours

    # Calculate individual task costs
    task_costs = [
        (Decimal(hours) * hourly_rate).quantize(Decimal("0.01"))
        for hours in task_hours
    ]

    # Calculate project financial totals
    base_cost = Decimal(base_hours) * hourly_rate
    contingency_cost = contingency_hours * hourly_rate
    total_cost = total_hours * hourly_rate

    # Return structured calculation results
    return {
        "base_hours": base_hours,
        "contingency_hours": contingency_hours,
        "total_hours": total_hours,
        "hourly_rate": hourly_rate,
        "base_cost_eur": base_cost.quantize(Decimal("0.01")),
        "contingency_cost_eur": contingency_cost.quantize(Decimal("0.01")),
        "total_cost_eur": total_cost.quantize(Decimal("0.01")),
        "task_costs_eur": task_costs,
    }
