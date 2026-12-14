
# ============================================================
# AI Project Estimator - Prompt Template Tests
# ============================================================
# Validates versioned Jinja2 prompt rendering.
#
# Main responsibilities:
# - Verify user description rendering.
# - Verify project type rendering.
# - Verify conditional output formats.
# - Verify conditional detail levels.
# - Verify reference example inclusion.
#
# These tests do not require LLM API calls.
# ============================================================

from app.prompts.loader import render_estimation_prompt
from app.schemas.estimation_form import EstimationRequest


# ============================================================
# Test request helper
# ============================================================

def create_request(
    project_type="web_saas",
    detail_level="summary",
    output_format="phases_table",
):
    return EstimationRequest(
        description="Develop a CRM for a company with 200 employees.",
        project_type=project_type,
        detail_level=detail_level,
        output_format=output_format,
    )


# ============================================================
# User prompt validation
# ============================================================

def test_user_prompt_contains_description():

    request = create_request()

    _, user_prompt = render_estimation_prompt(request)

    assert request.description in user_prompt
    assert "<project_description>" in user_prompt
    assert "</project_description>" in user_prompt


# ============================================================
# Project type validation
# ============================================================

def test_system_prompt_contains_project_type():

    request = create_request(
        project_type="web_saas"
    )

    system_prompt, _ = render_estimation_prompt(request)

    assert "web saas projects" in system_prompt


# ============================================================
# Output format validation
# ============================================================

def test_phases_table_output_format():

    request = create_request(
        output_format="phases_table"
    )

    system_prompt, _ = render_estimation_prompt(request)

    assert "Markdown table" in system_prompt
    assert "duration_weeks" in system_prompt
    assert "descriptive paragraphs" not in system_prompt


def test_line_items_output_format():

    request = create_request(
        output_format="line_items"
    )

    system_prompt, _ = render_estimation_prompt(request)

    assert "itemized list" in system_prompt
    assert "duration_weeks" not in system_prompt


def test_narrative_output_format():

    request = create_request(
        output_format="narrative"
    )

    system_prompt, _ = render_estimation_prompt(request)

    assert "descriptive paragraphs" in system_prompt
    assert "duration_weeks" not in system_prompt


# ============================================================
# Detail level validation
# ============================================================

def test_summary_detail_level():

    request = create_request(
        detail_level="summary"
    )

    system_prompt, _ = render_estimation_prompt(request)

    assert "concise executive summary" in system_prompt
    assert "List assumptions for each project phase" not in system_prompt


def test_medium_detail_level():

    request = create_request(
        detail_level="medium"
    )

    system_prompt, _ = render_estimation_prompt(request)

    assert "balanced estimation" in system_prompt


def test_detailed_detail_level():

    request = create_request(
        detail_level="detailed"
    )

    system_prompt, _ = render_estimation_prompt(request)

    assert "comprehensive estimation" in system_prompt
    assert "List assumptions for each project phase" in system_prompt
    assert "concise executive summary" not in system_prompt


# ============================================================
# Reference examples validation
# ============================================================

def test_reference_examples_are_included():

    request = create_request()

    system_prompt, _ = render_estimation_prompt(request)

    assert "<reference_examples>" in system_prompt
    assert '<example id="1">' in system_prompt
    assert '<example id="2">' in system_prompt
    assert "</reference_examples>" in system_prompt
