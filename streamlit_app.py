
# ============================================================
# AI Project Estimator - Streamlit Product UI
# ============================================================
# Main responsibilities:
# - Collect structured project requirements.
# - Support standard and structured estimation modes.
# - Communicate with the FastAPI backend.
# - Display generated estimations.
# - Display mathematical evaluation results.
# - Display LLM observability metrics.
# - Track cumulative session usage.
# ============================================================

import httpx
import streamlit as st

from app.schemas.estimation_form import (
    ProjectType,
    DetailLevel,
    OutputFormat,
)


# ============================================================
# Application configuration
# ============================================================

API_URL = "http://127.0.0.1:8000/estimate"

st.set_page_config(
    page_title="AI Project Estimator",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("AI Project Estimator")

st.caption(
    "Generate software project estimations using AI."
)


# ============================================================
# Session state initialization
# ============================================================

if "last_result" not in st.session_state:
    st.session_state.last_result = None

if "usage_history" not in st.session_state:
    st.session_state.usage_history = []


# ============================================================
# Project estimation form
# ============================================================

with st.form("estimation_form"):

    description = st.text_area(
        "Project description",
        placeholder="Describe the software project...",
        height=180,
        max_chars=2000,
    )

    project_type = st.selectbox(
        "Project type",
        options=[item.value for item in ProjectType],
    )

    detail_level = st.selectbox(
        "Detail level",
        options=[item.value for item in DetailLevel],
    )

    output_format = st.selectbox(
        "Output format",
        options=[item.value for item in OutputFormat],
    )

    estimation_mode = st.radio(
        "Estimation Mode",
        options=["Structured", "Standard"],
        horizontal=True,
        help=(
            "Structured mode uses validated LLM output "
            "and deterministic Python calculations."
        ),
    )

    submitted = st.form_submit_button(
        "Generate Estimation"
    )


# ============================================================
# Request processing
# ============================================================

if submitted:

    if len(description.strip()) < 20:

        st.warning(
            "Please enter at least 20 characters."
        )

    else:

        payload = {
            "description": description.strip(),
            "project_type": project_type,
            "detail_level": detail_level,
            "output_format": output_format,
        }

        try:

            with st.spinner("Generating project estimation..."):

                response = httpx.post(
                    API_URL,
                    params={
                        "structured": (
                            estimation_mode == "Structured"
                        )
                    },
                    json=payload,
                    timeout=120.0,
                )

                response.raise_for_status()

                result = response.json()

            # Store the latest successful estimation
            st.session_state.last_result = result
            st.session_state.render_detail_level = detail_level
            st.session_state.render_output_format = output_format

            # Track successful request usage
            metrics = result.get("metrics")

            if metrics:
                st.session_state.usage_history.append(
                    metrics
                )

            st.success(
                "Estimation generated successfully."
            )

        except httpx.HTTPStatusError as error:

            st.error(
                f"API error: {error.response.status_code}"
            )

        except httpx.RequestError:

            st.error(
                "Unable to complete the API request. "
                "Make sure FastAPI is running."
            )



# ============================================================
# Estimation display and presentation controls
# ============================================================

last_result = st.session_state.last_result

if last_result:

    st.divider()

    st.subheader("Latest Successful Estimation")

    result_mode = (
        "Structured"
        if last_result.get("plan") is not None
        else "Standard"
    )

    st.caption(
        f"Prompt version: {last_result['prompt_version']} "
        f"| Mode: {result_mode}"
    )

    # Allow presentation changes for structured estimations
    if last_result.get("plan") is not None:

        with st.form("presentation_form"):

            st.subheader("Change Presentation")

            st.caption(
                "Change the presentation of the existing project "
                "without generating a new estimation or using "
                "additional LLM tokens."
            )

            col1, col2 = st.columns(2)

            with col1:

                render_detail = st.selectbox(
                    "Presentation Detail Level",
                    options=[
                        item.value for item in DetailLevel
                    ],
                    key="render_detail_level",
                )

            with col2:

                render_format = st.selectbox(
                    "Presentation Output Format",
                    options=[
                        item.value for item in OutputFormat
                    ],
                    key="render_output_format",
                )

            render_submitted = st.form_submit_button(
                "Change Presentation"
            )

        if render_submitted:

            render_payload = {
                "plan": last_result["plan"],
                "detail_level": render_detail,
                "output_format": render_format,
            }

            try:

                response = httpx.post(
                    f"{API_URL}/render",
                    json=render_payload,
                    timeout=30.0,
                )

                response.raise_for_status()

                # Update presentation without changing the plan
                # or recording additional LLM usage.
                last_result["text"] = response.json()["text"]

                st.session_state.last_result = last_result

                st.success(
                    "Presentation updated successfully. "
                    "No additional LLM tokens consumed."
                )

            except httpx.HTTPStatusError as error:

                st.error(
                    f"Presentation error: "
                    f"{error.response.status_code}"
                )

            except httpx.RequestError:

                st.error(
                    "Unable to connect to the estimation API."
                )

    # Display the current presentation
    st.markdown(last_result["text"])



# ============================================================
# LLM observability sidebar
# ============================================================

with st.sidebar:

    st.header("LLM Observability")

    metrics = (
        last_result.get("metrics")
        if last_result
        else None
    )

    if metrics:

        st.caption("Estimation Mode")
        st.write(result_mode)

        st.caption("Provider")
        st.write(metrics["provider"])

        st.caption("Model")
        st.write(metrics["model"])

        st.caption("Prompt Version")
        st.write(last_result["prompt_version"])

        st.divider()

        st.metric(
            "Input Tokens",
            f"{metrics['input_tokens']:,}",
        )

        st.metric(
            "Output Tokens",
            f"{metrics['output_tokens']:,}",
        )

        st.metric(
            "Total Tokens",
            f"{metrics['total_tokens']:,}",
        )

        st.metric(
            "Estimated API Cost (USD)",
            f"${metrics['cost_usd']:.6f}",
        )

        st.metric(
            "Latency",
            f"{metrics['latency_ms'] / 1000:.2f} s",
        )

        first_token_ms = metrics.get("first_token_ms")

        st.metric(
            "First Token Latency",
            (
                f"{first_token_ms:.2f} ms"
                if first_token_ms is not None
                else "N/A"
            ),
        )

        st.caption("Stop Reason")
        st.write(metrics["stop_reason"])

        st.caption("Message ID")
        st.code(metrics["message_id"])

    else:

        st.info("Generate an estimation to view LLM metrics.")


    # ========================================================
    # Structured output evaluation
    # ========================================================

    st.divider()

    st.header("Estimation Evaluation")

    evaluation = (
        last_result.get("evaluation")
        if last_result
        else None
    )

    if evaluation:

        st.success("Structured schema validated.")

        passed_checks = evaluation["passed_checks"]
        total_checks = evaluation["total_checks"]

        st.metric(
            "Mathematical Checks",
            f"{passed_checks}/{total_checks}",
        )

        consistency_score = (
            passed_checks / total_checks
        ) * 100

        st.metric(
            "Mathematical Consistency",
            f"{consistency_score:.1f}%",
        )

        if evaluation["passed"]:

            st.success(
                "All mathematical checks passed."
            )

        else:

            st.error(
                "Mathematical validation failed."
            )

        st.caption(
            "Calculation method: Deterministic Python."
        )

    else:

        st.info(
            "Mathematical evaluation is available "
            "in Structured mode."
        )


    # ========================================================
    # Cumulative session usage
    # ========================================================

    st.divider()

    st.header("Session Usage")

    history = st.session_state.usage_history

    total_requests = len(history)

    total_input_tokens = sum(
        item["input_tokens"]
        for item in history
    )

    total_output_tokens = sum(
        item["output_tokens"]
        for item in history
    )

    total_cost = sum(
        item["cost_usd"]
        for item in history
    )

    st.metric("Successful Requests", total_requests)

    st.metric(
        "Session Input Tokens",
        f"{total_input_tokens:,}",
    )

    st.metric(
        "Session Output Tokens",
        f"{total_output_tokens:,}",
    )

    st.metric(
        "Session Total Tokens",
        f"{total_input_tokens + total_output_tokens:,}",
    )

    st.metric(
        "Session Estimated Cost (USD)",
        f"${total_cost:.6f}",
    )
