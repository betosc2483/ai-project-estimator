# ============================================================
# AI Project Estimator - Estimation Renderer
# ============================================================
# Converts validated project data into a readable estimation.
#
# Main responsibilities:
# - Build the project summary.
# - Generate the task breakdown table.
# - Display calculated hours and financial totals.
# - Present the recommended team, risks and assumptions.
#
# Financial values are provided by the Calculation Engine.
# No additional LLM calls are required.
# ============================================================

from app.schemas.project_plan import ProjectPlan


# ============================================================
# Markdown estimation rendering
# ============================================================

def render_project_estimation(
    plan: ProjectPlan,
    totals: dict,
) -> str:

    # Build project summary
    lines = [
        f"# {plan.title}",
        "",
        "## 1. Resumen del proyecto",
        "",
        plan.summary,
        "",
        "## 2. Desglose de tareas",
        "",
        "| Tarea | Descripción | Horas | Costo (EUR) |",
        "| --- | --- | ---: | ---: |",
    ]

    # Build task breakdown using calculated costs
    for task, cost in zip(
        plan.tasks,
        totals["task_costs_eur"],
        strict=True,
    ):
        name = task.name.replace("|", "\\|").replace("\n", " ")
        description = task.description.replace("|", "\\|").replace("\n", " ")

        lines.append(
            f"| {name} | {description} | "
            f"{task.hours} | {cost:,.2f} |"
        )

    # Add contingency and financial totals
    lines.extend([
        f"| Contingencia | Reserva para imprevistos | "
        f"{totals['contingency_hours']} | "
        f"{totals['contingency_cost_eur']:,.2f} |",
        f"| **TOTAL** | | **{totals['total_hours']}** | "
        f"**{totals['total_cost_eur']:,.2f}** |",
        "",
        "## 3. Resumen de horas y costos",
        "",
        f"- Horas base: {totals['base_hours']}",
        f"- Horas de contingencia: {totals['contingency_hours']}",
        f"- Horas totales: {totals['total_hours']}",
        f"- Tarifa de referencia: {totals['hourly_rate']} EUR/hora",
        f"- Costo base: {totals['base_cost_eur']:,.2f} EUR",
        f"- Costo total estimado: {totals['total_cost_eur']:,.2f} EUR",
        "",
        "## 4. Equipo recomendado",
        "",
    ])

    # Render recommended team
    for role in plan.recommended_team:
        lines.append(f"- {role}")

    # Render project risks
    lines.extend(["", "## 5. Riesgos", ""])

    for risk in plan.risks:
        lines.append(f"- {risk}")

    # Render project assumptions
    lines.extend(["", "## 6. Supuestos", ""])

    for assumption in plan.assumptions:
        lines.append(f"- {assumption}")

    # Add estimation disclaimer
    lines.extend([
        "",
        "---",
        "",
        "**Calculation method:** Deterministic Python calculations.",
        "",
        "*Estimación preliminar con tarifas de referencia ficticias. "
        "Requiere validación humana antes de su uso comercial.*",
    ])

    # Return formatted Markdown
    return "\n".join(lines)
