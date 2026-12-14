
# ============================================================
# AI Project Estimator - Form Estimation Renderer
# ============================================================
# Renders validated project estimations using different
# output formats and detail levels.
#
# Financial totals are provided by the Calculation Engine.
# No LLM calls are required for presentation.
# ============================================================

from app.schemas.form_project_plan import FormProjectPlan
from app.schemas.estimation_form import DetailLevel, OutputFormat


# ============================================================
# Structured estimation rendering
# ============================================================

def render_form_estimation(
    plan: FormProjectPlan,
    totals: dict,
    detail_level: DetailLevel,
    output_format: OutputFormat,
) -> str:

    lines = [
        f"# {plan.title}",
        "",
        "## Executive Summary",
        plan.summary,
        "",
        "## Estimation Breakdown",
        "",
    ]

    # Retrieve calculated task costs
    task_costs = totals["task_costs_eur"]
    task_index = 0

    # Initialize phase table
    if output_format == OutputFormat.PHASES_TABLE:

        lines.extend([
            "| Phase | Duration (weeks) | Hours | Cost (EUR) |",
            "|---|---:|---:|---:|",
        ])

    # Render individual project phases
    for phase in plan.phases:

        phase_hours = sum(
            task.hours for task in phase.tasks
        )

        phase_costs = task_costs[
            task_index:task_index + len(phase.tasks)
        ]

        phase_cost = sum(phase_costs)

        task_index += len(phase.tasks)

        # Phase table format
        if output_format == OutputFormat.PHASES_TABLE:

            lines.append(
                f"| {phase.name} | "
                f"{phase.duration_weeks:g} | "
                f"{phase_hours:,} | "
                f"{phase_cost:,.2f} |"
            )

        # Individual task format
        elif output_format == OutputFormat.LINE_ITEMS:

            lines.extend([
                "",
                f"### {phase.name}",
                "",
            ])

            for task, cost in zip(
                phase.tasks,
                phase_costs,
                strict=True,
            ):

                lines.append(
                    f"- **{task.name}:** "
                    f"{task.hours} hours | "
                    f"€{cost:,.2f}"
                )

                if detail_level != DetailLevel.SUMMARY:
                    lines.append(
                        f"  - {task.description}"
                    )

        # Narrative format
        elif output_format == OutputFormat.NARRATIVE:

            lines.extend([
                "",
                f"**{phase.name}** requires an estimated "
                f"{phase_hours} hours over "
                f"{phase.duration_weeks:g} weeks, "
                f"with a base cost of €{phase_cost:,.2f}.",
            ])

            if detail_level != DetailLevel.SUMMARY:

                descriptions = "; ".join(
                    f"{task.name}: {task.description}"
                    for task in phase.tasks
                )

                lines.append(descriptions)

    # Additional task information for table format
    if (
        output_format == OutputFormat.PHASES_TABLE
        and detail_level != DetailLevel.SUMMARY
    ):

        lines.extend([
            "",
            "## Task Breakdown",
        ])

        for phase in plan.phases:

            lines.extend([
                "",
                f"### {phase.name}",
            ])

            for task in phase.tasks:

                lines.append(
                    f"- **{task.name}:** {task.hours} hours"
                )

                if detail_level == DetailLevel.DETAILED:

                    lines.append(
                        f"  - {task.description}"
                    )

    # Deterministic financial summary
    lines.extend([
        "",
        "## Cost Summary",
        "",
        f"- Base hours: **{totals['base_hours']:,}**",
        f"- Contingency hours: "
        f"**{totals['contingency_hours']:,}**",
        f"- Total hours: **{totals['total_hours']:,}**",
        f"- Hourly rate: "
        f"€{totals['hourly_rate']:,.2f}",
        f"- Base cost: "
        f"€{totals['base_cost_eur']:,.2f}",
        f"- Contingency cost: "
        f"€{totals['contingency_cost_eur']:,.2f}",
        f"- **Total estimated cost: "
        f"€{totals['total_cost_eur']:,.2f}**",
    ])

    # Project context
    sections = [
        ("Recommended Team", plan.recommended_team),
        ("Risks", plan.risks),
        ("Assumptions", plan.assumptions),
        ("Missing Information", plan.missing_information),
    ]

    for title, items in sections:

        if items:

            lines.extend([
                "",
                f"## {title}",
                "",
            ])

            if detail_level == DetailLevel.SUMMARY:

                lines.append("; ".join(items))

            else:

                lines.extend(
                    f"- {item}" for item in items
                )

    # Detailed phase assumptions
    if detail_level == DetailLevel.DETAILED:

        lines.extend([
            "",
            "## Phase Assumptions",
        ])

        for phase in plan.phases:

            if phase.assumptions:

                lines.extend([
                    "",
                    f"### {phase.name}",
                ])

                lines.extend(
                    f"- {item}"
                    for item in phase.assumptions
                )

    # Calculation and scheduling transparency
    lines.extend([
        "",
        "---",
        "",
        "**Calculation method:** "
        "Deterministic Python calculations.",
        "",
        "*Phase durations are preliminary estimates. "
        "The overall schedule depends on dependencies, "
        "parallel execution and resource availability.*",
    ])

    return "\n".join(lines)
