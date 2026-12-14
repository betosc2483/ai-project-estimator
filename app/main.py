
# ============================================================
# AI Project Estimator - FastAPI Application
# ============================================================
# Application initialization, API metadata and route registration.
# ============================================================

from fastapi import FastAPI

from app.routers import estimations


app = FastAPI(
    title="AI Project Estimator - LIDR",
    description=(
        "AI-powered software project estimation using versioned "
        "Jinja2 prompts, Anthropic Structured Output, "
        "deterministic calculations and LLM observability."
    ),
    version="0.3.0",
)


app.include_router(estimations.router)


@app.get("/health")
def health():
    return {"status": "healthy"}
