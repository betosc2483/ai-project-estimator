# ============================================================
# AI Project Estimator - Streamlit Frontend
# ============================================================
# Provides a conversational interface for software estimation.
#
# Main responsibilities:
# - Chat interface and session history.
# - Real-time LLM response streaming.
# - Standard and structured estimation modes.
# - Token usage and latency monitoring.
# - API cost and session usage tracking.
# - CAG context visualization.
# - Display deterministic project calculations.
#
# Business logic is handled by app/services/.
# ============================================================

import asyncio
import traceback

import streamlit as st

from app.context.examples import ESTIMATION_EXAMPLES
from app.services.llm_service import (
    stream_estimation,
    build_system_prompt,
    build_structured_prompt,
    finalize_structured_estimation,
)


# ============================================================
# Streaming and structured estimation processing
# ============================================================

async def render_stream(
    transcription: str,
    structured: bool = False,
):
    placeholder = st.empty()
    response = ""
    metrics = {}

    if structured:
        placeholder.info("Generating structured project plan...")

    # Receive LLM response fragments
    async for text in stream_estimation(
        transcription,
        metrics,
        structured=structured,
    ):
        response += text

        if not structured:
            placeholder.markdown(response)

    # Identify generation mode
    metrics["mode"] = "structured" if structured else "standard"

    # Validate, calculate and evaluate structured estimates
    try:
        if structured:
            response = finalize_structured_estimation(
                response,
                metrics.get("stop_reason"),
                metrics=metrics,
            )

            placeholder.markdown(response)

    except Exception:
        placeholder.empty()
        raise

    finally:

        # Store observability and evaluation metrics
        st.session_state.last_metrics = metrics

        # Initialize session usage history
        if "usage_history" not in st.session_state:
            st.session_state.usage_history = []

        # Store completed LLM request metrics
        st.session_state.usage_history.append(metrics.copy())

    return response


# ============================================================
# Page configuration and application header
# ============================================================

st.set_page_config(
    page_title="AI Project Estimator",
    page_icon="🚀",
    layout="wide",
)

st.title("AI Project Estimator")

st.caption(
    "AI-powered software project estimation using CAG"
)


# ============================================================
# Estimation mode selection
# ============================================================

estimation_mode = st.sidebar.radio(
    "Estimation Mode",
    ["Standard", "Structured"],
)

structured_mode = estimation_mode == "Structured"


# ============================================================
# Chat interface and conversation history
# ============================================================

# Initialize conversation history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display conversation history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Receive user input
if prompt := st.chat_input("Paste your meeting transcription..."):
    st.session_state.messages.append({
        "role": "user",
        "content": prompt,
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate assistant response
    with st.chat_message("assistant"):
        if len(prompt.strip()) < 50:
            st.warning("Please provide at least 50 characters.")

        else:
            try:
                response = asyncio.run(
                    render_stream(
                        prompt,
                        structured=structured_mode,
                    )
                )

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": response,
                })

            except Exception as exc:
                traceback.print_exc()

                st.error(
                    f"Unable to generate the estimation: "
                    f"{type(exc).__name__}"
                )


# ============================================================
# Observability sidebar
# ============================================================

with st.sidebar:
    st.header("LLM Observability")

    metrics = st.session_state.get("last_metrics")

    # Display last generation metrics
    if metrics:
        st.success("Metrics collected")

        st.write("Provider:", metrics["provider"])
        st.write("Model:", metrics["model"])
        st.write(
            "Generation mode:",
            metrics.get("mode", "standard"),
        )

        st.divider()

        # Token usage metrics
        st.metric("Input tokens", metrics["input_tokens"])
        st.metric("Output tokens", metrics["output_tokens"])
        st.metric("Total tokens", metrics["total_tokens"])

        # Estimated API cost
        cost = metrics.get("cost_usd")

        st.metric(
            "Estimated API cost (USD)",
            f"${cost:.6f}" if cost is not None else "N/A",
        )

        st.divider()

        # Performance metrics
        st.metric(
            "Time to first token (ms)",
            metrics["first_token_ms"],
        )

        st.metric(
            "Total latency (ms)",
            metrics["latency_ms"],
        )

        # Generation completion status
        st.write("Stop reason:", metrics["stop_reason"])

        # Provider message identification
        with st.expander("Trace details"):
            st.write("Message ID:", metrics["message_id"])

    else:
        st.info("Waiting for the first estimation.")


    # --------------------------------------------------------
    # Estimation quality evaluation
    # --------------------------------------------------------

    st.divider()
    st.subheader("Estimation Evaluation")

    evaluation = (
        metrics.get("evaluation")
        if metrics
        else None
    )

    if evaluation:

        # Display mathematical validation status
        if evaluation["passed"]:
            st.success("Mathematical validation passed")
        else:
            st.error("Mathematical validation failed")

        # Display evaluation score
        st.metric(
            "Mathematical Accuracy",
            f"{evaluation['accuracy_score']:.2f}%",
        )

        st.progress(
            evaluation["accuracy_score"] / 100
        )

        st.metric(
            "Validation checks",
            f"{evaluation['passed_checks']}/"
            f"{evaluation['total_checks']}",
        )

        # Display schema validation status
        if metrics.get("schema_validated"):
            st.success("Pydantic schema validated")

        # Display individual validation results
        with st.expander("Evaluation details"):

            for check, passed in evaluation["checks"].items():

                label = check.replace("_", " ").title()

                if passed:
                    st.write(f"✅ {label}: PASS")
                else:
                    st.write(f"❌ {label}: FAIL")

        # Display calculated project metrics
        st.metric(
            "Estimated project hours",
            str(metrics["project_total_hours"]),
        )

        st.metric(
            "Estimated project cost (EUR)",
            f"€{metrics['project_cost_eur']:,.2f}",
        )

    else:
        st.info(
            "No evaluation available for the last request."
        )


    # --------------------------------------------------------
    # Session usage tracking
    # --------------------------------------------------------

    st.divider()
    st.subheader("Session Usage")

    history = st.session_state.get("usage_history", [])

    total_requests = len(history)

    total_tokens = sum(
        item["total_tokens"] for item in history
    )

    total_cost = sum(
        item["cost_usd"]
        for item in history
        if item.get("cost_usd") is not None
    )

    st.metric("Completed requests", total_requests)
    st.metric("Session total tokens", total_tokens)
    st.metric(
        "Known session cost (USD)",
        f"${total_cost:.6f}",
    )

    # --------------------------------------------------------
    # CAG context visualization
    # --------------------------------------------------------

    st.divider()
    st.subheader("CAG Context")

    st.metric(
        "Reference examples",
        len(ESTIMATION_EXAMPLES),
    )

    # Display system prompt for the selected estimation mode
    with st.expander("Active system prompt"):
        active_prompt = (
            build_structured_prompt()
            if structured_mode
            else build_system_prompt()
        )

        st.code(active_prompt, language="text")

    # Display static CAG reference estimations
    with st.expander("Reference estimations"):
        st.json(ESTIMATION_EXAMPLES)
    