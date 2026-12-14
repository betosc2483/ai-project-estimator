
# ============================================================
# AI Project Estimator - API Router
# ============================================================
# Main responsibilities:
# - Validate estimation requests.
# - Coordinate versioned prompt rendering.
# - Generate standard and structured estimations.
# - Calculate and validate project totals.
# - Render existing project plans without additional LLM calls.
# ============================================================

from fastapi import APIRouter, HTTPException

from app.schemas.estimation_form import (
    EstimationRequest,
    EstimationResponse,
    EstimationRenderRequest,
    EstimationRenderResponse,
)

from app.schemas.form_project_plan import FormProjectPlan

from app.prompts.loader import (
    render_estimation_prompt,
    render_structured_estimation_prompt,
)

from app.services.llm_service import generate_form_estimation
from app.services.form_estimation import calculate_form_estimation
from app.services.form_estimation_renderer import render_form_estimation


# ============================================================
# Router configuration
# ============================================================

router = APIRouter(
    tags=["estimations"]
)


# ============================================================
# Versioned estimation endpoint
# ============================================================

@router.post(
    "/estimate",
    response_model=EstimationResponse,
)
async def estimate_form(
    request: EstimationRequest,
    structured: bool = False,
):

    prompt_version = "v1"
    metrics = {}

    # Select the appropriate prompt template
    if structured:

        system_prompt, user_prompt = (
            render_structured_estimation_prompt(
                request,
                version=prompt_version,
            )
        )

    else:

        system_prompt, user_prompt = (
            render_estimation_prompt(
                request,
                version=prompt_version,
            )
        )

    try:

        # Generate the LLM response
        raw_response = await generate_form_estimation(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            metrics=metrics,
            structured=structured,
        )

        # Standard text generation
        if not structured:

            return EstimationResponse(
                text=raw_response,
                prompt_version=prompt_version,
                metrics=metrics,
            )

        # Validate structured LLM output
        plan = FormProjectPlan.model_validate_json(
            raw_response
        )

        # Calculate and evaluate project totals
        totals, evaluation = calculate_form_estimation(
            plan
        )

        # Render the requested presentation
        estimation = render_form_estimation(
            plan=plan,
            totals=totals,
            detail_level=request.detail_level,
            output_format=request.output_format,
        )

        return EstimationResponse(
            text=estimation,
            prompt_version=prompt_version,
            metrics=metrics,
            plan=plan,
            evaluation=evaluation,
        )

    except ValueError as error:

        raise HTTPException(
            status_code=502,
            detail="Estimation generation or validation failed.",
        ) from error


# ============================================================
# Estimation presentation endpoint
# ============================================================

@router.post(
    "/estimate/render",
    response_model=EstimationRenderResponse,
)
async def render_estimate(
    request: EstimationRenderRequest,
):

    try:

        # Recalculate and validate project totals
        totals, _ = calculate_form_estimation(
            request.plan
        )

        # Render without additional LLM calls
        estimation = render_form_estimation(
            plan=request.plan,
            totals=totals,
            detail_level=request.detail_level,
            output_format=request.output_format,
        )

        return EstimationRenderResponse(
            text=estimation,
        )

    except ValueError as error:

        raise HTTPException(
            status_code=422,
            detail="Unable to render the project estimation.",
        ) from error
