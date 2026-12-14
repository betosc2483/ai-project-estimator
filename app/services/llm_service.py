# ============================================================
# AI Project Estimator - LLM Service
# ============================================================
# Manages the integration between the application and the LLM.
#
# Main responsibilities:
# - Build system prompts using CAG reference examples.
# - Generate standard software estimations.
# - Support structured project generation.
# - Stream LLM responses in real time.
# - Collect token usage and performance metrics.
# - Integrate API cost calculations.
#
# Project financial calculations are handled separately.
# ============================================================

from time import perf_counter

from anthropic import AsyncAnthropic

from app.config import get_settings
from app.context.examples import ESTIMATION_EXAMPLES
from app.schemas.project_plan import ProjectPlan
from app.services.pricing import calculate_cost
from app.services.estimation_calculator import calculate_project_totals
from app.services.estimation_renderer import render_project_estimation
from app.services.evaluation import evaluate_estimation
from app.schemas.form_project_plan import FormProjectPlan


# ============================================================
# CAG system prompt construction
# ============================================================

def build_system_prompt() -> str:
    references = []

    for number, example in enumerate(ESTIMATION_EXAMPLES, start=1):
        references.append(
            f"=== REFERENCIA {number} ===\n"
            f"Solicitud: {example['meeting_summary'].strip()}\n"
            f"Estimación: {example['estimation'].strip()}"
        )

    references_text = "\n\n".join(references)

    return f"""
Eres un experto en estimación de proyectos de software.

Tu tarea es analizar una solicitud de un cliente y generar
una estimación inicial de desarrollo.

Utiliza los siguientes ejemplos ficticios como referencias
para el desglose de tareas, horas y costos.

No presentes los precios ficticios como tarifas verificadas.
Si faltan requisitos importantes, indica los supuestos.
No inventes características que el cliente no haya solicitado.

La respuesta debe incluir:
1. Resumen del proyecto.
2. Desglose de tareas con horas y costos.
3. Horas y costo total estimados.
4. Equipo recomendado.
5. Riesgos y supuestos.

Utiliza EUR como moneda de referencia.

=== ESTIMACIONES DE REFERENCIA ===

{references_text}

=== FIN DE REFERENCIAS ===
"""


# ============================================================
# Standard estimation generation - Non-streaming
# ============================================================

async def generate_estimation(transcription: str) -> dict:
    settings = get_settings()

    async with AsyncAnthropic(
        api_key=settings.ANTHROPIC_API_KEY
    ) as client:
        response = await client.messages.create(
            model=settings.LLM_MODEL,
            max_tokens=1500,
            system=build_system_prompt(),
            messages=[
                {
                    "role": "user",
                    "content": transcription,
                }
            ],
        )

    estimation = "\n".join(
        block.text
        for block in response.content
        if block.type == "text"
    )

    return {
        "estimation": estimation,
        "model": response.model,
        "provider": settings.LLM_PROVIDER,
    }


# ============================================================
# Structured project estimation prompt
# ============================================================

def build_structured_prompt() -> str:
    return build_system_prompt() + """

    STRUCTURED OUTPUT REQUIREMENTS:

    - Identify the project requirements.
    - Break down the project into individual tasks.
    - Estimate the base hours required for each task.
    - Identify the recommended team, risks and assumptions.
    - Do not include contingency as a task.
    - Do not calculate costs, rates or total hours.
    - Return only the data required by the ProjectPlan schema.
    - These output rules override the previous output format.

    All financial calculations and project totals will be
    handled by the deterministic Python Calculation Engine.
    """


# ============================================================
# Real-time streaming and observability
# ============================================================

async def stream_estimation(
    transcription: str,
    metrics: dict | None = None,
    structured: bool = False,
):
    settings = get_settings()

    # Select estimation mode and output format
    system_prompt = (
        build_structured_prompt()
        if structured
        else build_system_prompt()
    )

    format_options = (
        {"output_format": ProjectPlan}
        if structured
        else {}
    )

    # Initialize performance tracking
    start_time = perf_counter()
    first_token_ms = None

    # Initialize LLM client and streaming request
    async with AsyncAnthropic(
        api_key=settings.ANTHROPIC_API_KEY
    ) as client:

        async with client.messages.stream(
            model=settings.LLM_MODEL,
            max_tokens=3000,
            system=system_prompt,
            messages=[
                {
                    "role": "user",
                    "content": transcription,
                }
            ],
            **format_options,
        ) as stream:

            # Stream fragments and measure first-token latency
            async for text in stream.text_stream:
                if first_token_ms is None:
                    first_token_ms = round(
                        (perf_counter() - start_time) * 1000, 2
                    )

                yield text

            # Retrieve final response metadata
            final_message = await stream.get_final_message()

            # Collect usage, latency and API cost metrics
            if metrics is not None:
                metrics.update({
                    "provider": "anthropic",
                    "model": final_message.model,
                    "message_id": final_message.id,
                    "input_tokens": final_message.usage.input_tokens,
                    "output_tokens": final_message.usage.output_tokens,
                    "total_tokens": (
                        final_message.usage.input_tokens
                        + final_message.usage.output_tokens
                    ),
                    "first_token_ms": first_token_ms,
                    "latency_ms": round(
                        (perf_counter() - start_time) * 1000, 2
                    ),
                    "stop_reason": final_message.stop_reason,
                    "cost_usd": calculate_cost(
                        final_message.model,
                        final_message.usage.input_tokens,
                        final_message.usage.output_tokens,
                    ),
                })



# ============================================================
# Structured estimation processing and evaluation
# ============================================================

def finalize_structured_estimation(
    raw_response: str,
    stop_reason: str | None,
    metrics: dict | None = None,
) -> str:

    # Reject incomplete LLM responses
    if stop_reason != "end_turn":
        raise ValueError(
            f"Incomplete LLM response: {stop_reason}"
        )

    # Validate structured project data
    plan = ProjectPlan.model_validate_json(raw_response)

    # Calculate project hours and financial totals
    totals = calculate_project_totals(
        [task.hours for task in plan.tasks]
    )

    # Evaluate mathematical consistency
    evaluation = evaluate_estimation(plan, totals)

    # Store evaluation and project metrics
    if metrics is not None:
        metrics["evaluation"] = evaluation
        metrics["schema_validated"] = True
        metrics["project_base_hours"] = totals["base_hours"]
        metrics["project_total_hours"] = totals["total_hours"]
        metrics["project_cost_eur"] = totals["total_cost_eur"]

    # Reject inconsistent financial calculations
    if not evaluation["passed"]:
        raise ValueError(
            "Project estimation failed mathematical validation."
        )

    # Generate the final Markdown estimation
    return render_project_estimation(plan, totals)



# ============================================================
# Versioned prompt estimation - Session 04
# ============================================================
# Supports standard and native structured output.
# Collects token usage, API cost and streaming latency.
# ============================================================

async def generate_form_estimation(
    system_prompt: str,
    user_prompt: str,
    metrics: dict | None = None,
    structured: bool = False,
) -> str:

    settings = get_settings()

    # Select the native structured output schema
    format_options = (
        {"output_format": FormProjectPlan}
        if structured
        else {}
    )

    # Initialize performance tracking
    start_time = perf_counter()
    first_token_ms = None
    fragments = []

    # Initialize the Anthropic client
    async with AsyncAnthropic(
        api_key=settings.ANTHROPIC_API_KEY
    ) as client:

        async with client.messages.stream(
            model=settings.LLM_MODEL,
            max_tokens=6000 if structured else 3000,
            system=system_prompt,
            messages=[
                {
                    "role": "user",
                    "content": user_prompt,
                }
            ],
            **format_options,
        ) as stream:

            # Collect streamed response fragments
            async for text in stream.text_stream:

                if text and first_token_ms is None:
                    first_token_ms = round(
                        (perf_counter() - start_time) * 1000,
                        2,
                    )

                fragments.append(text)

            # Retrieve final response metadata
            response = await stream.get_final_message()

    # Collect LLM observability metrics
    if metrics is not None:

        metrics.update({
            "provider": "anthropic",
            "model": response.model,
            "message_id": response.id,
            "input_tokens": response.usage.input_tokens,
            "output_tokens": response.usage.output_tokens,
            "total_tokens": (
                response.usage.input_tokens
                + response.usage.output_tokens
            ),
            "latency_ms": round(
                (perf_counter() - start_time) * 1000, 2
            ),
            "first_token_ms": first_token_ms,
            "stop_reason": response.stop_reason,
            "cost_usd": calculate_cost(
                response.model,
                response.usage.input_tokens,
                response.usage.output_tokens,
            ),
        })

    # Reject incomplete LLM responses
    if response.stop_reason != "end_turn":
        raise ValueError(
            f"Incomplete LLM response: {response.stop_reason}"
        )

    # Assemble the complete response
    return "".join(fragments)
