
# ============================================================
# AI Project Estimator - LLM Service
# ============================================================
# Main responsibilities:
# - Communicate with the Anthropic API.
# - Support standard and native structured output.
# - Collect streamed response fragments.
# - Measure token usage, API cost and latency.
# - Reject incomplete model responses.
#
# Prompt construction, financial calculations, validation
# and presentation are handled by separate components.
# ============================================================

from time import perf_counter

from anthropic import AsyncAnthropic

from app.config import get_settings
from app.schemas.form_project_plan import FormProjectPlan
from app.services.pricing import calculate_cost


# ============================================================
# Versioned estimation generation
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

    # Collect observability metrics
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
