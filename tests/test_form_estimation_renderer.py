
# ============================================================
# AI Project Estimator - Form Renderer Tests
# ============================================================
# Validates all presentation formats and detail levels.
#
# Main responsibilities:
# - Verify all nine presentation combinations.
# - Verify deterministic financial consistency.
# - Verify output format selection.
# - Verify detail level selection.
#
# No LLM API calls are required.
# ============================================================

import pytest

from app.schemas.estimation_form import DetailLevel, OutputFormat
from app.schemas.form_project_plan import FormProjectPlan
from app.services.form_estimation import calculate_form_estimation
from app.services.form_estimation_renderer import render_form_estimation


# ============================================================
# Reference project fixture
# ============================================================

@pytest.fixture
def sample_plan():

    return FormProjectPlan(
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
                "assumptions": [
                    "Requirements are available."
                ],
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
                "assumptions": [
                    "Hosting infrastructure is available."
                ],
            },
        ],
        recommended_team=["Software Developer"],
        risks=["Scope changes"],
        assumptions=["Standard web architecture"],
        missing_information=["Integration requirements"],
    )


# ============================================================
# Presentation and financial consistency tests
# ============================================================

@pytest.mark.parametrize("detail_level", list(DetailLevel))
@pytest.mark.parametrize("output_format", list(OutputFormat))
def test_renderer_preserves_estimation(
    sample_plan,
    detail_level,
    output_format,
):

    # Calculate deterministic project totals
    totals, evaluation = calculate_form_estimation(
        sample_plan
    )

    # Render the selected presentation
    result = render_form_estimation(
        plan=sample_plan,
        totals=totals,
        detail_level=detail_level,
        output_format=output_format,
    )

    # Verify financial consistency
    assert evaluation["passed"] is True
    assert "Base hours: **150**" in result
    assert "€7,500.00" in result
    assert "€750.00" in result
    assert "€8,250.00" in result

    # Verify selected output format
    if output_format == OutputFormat.PHASES_TABLE:

        assert "| Phase |" in result

    elif output_format == OutputFormat.LINE_ITEMS:

        assert "- **Requirements:**" in result
        assert "| Phase |" not in result

    elif output_format == OutputFormat.NARRATIVE:

        assert "**Design** requires" in result
        assert "| Phase |" not in result

    # Verify selected detail level
    if detail_level == DetailLevel.DETAILED:

        assert "## Phase Assumptions" in result
        assert "Requirements are available." in result

    else:

        assert "## Phase Assumptions" not in result

    # Verify calculation transparency
    assert "Deterministic Python calculations" in result
