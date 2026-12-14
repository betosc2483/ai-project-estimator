
# ============================================================
# AI Project Estimator - Structured Form Estimation
# ============================================================
# Connects the phase-based project plan with the existing
# deterministic calculation and evaluation engines.
#
# No financial calculations are performed by the LLM.
# ============================================================

from app.schemas.form_project_plan import FormProjectPlan
from app.schemas.project_plan import ProjectPlan
from app.services.estimation_calculator import calculate_project_totals
from app.services.evaluation import evaluate_estimation


# ============================================================
# Deterministic calculation and evaluation
# ============================================================

def calculate_form_estimation(
    plan: FormProjectPlan,
) -> tuple[dict, dict]:

    # Collect tasks from all project phases
    tasks = [
        task
        for phase in plan.phases
        for task in phase.tasks
    ]

    # Adapt the phase-based plan to the existing project schema
    base_plan = ProjectPlan(
        title=plan.title,
        summary=plan.summary,
        tasks=tasks,
        recommended_team=plan.recommended_team,
        risks=plan.risks,
        assumptions=plan.assumptions,
    )

    # Calculate project hours and financial totals
    totals = calculate_project_totals(
        [task.hours for task in tasks]
    )

    # Evaluate mathematical consistency
    evaluation = evaluate_estimation(
        base_plan,
        totals,
    )

    # Reject inconsistent financial calculations
    if not evaluation["passed"]:
        raise ValueError(
            "Project estimation failed mathematical validation."
        )

    return totals, evaluation
