
# ============================================================
# AI Project Estimator - Project Structure Tests
# ============================================================

from pathlib import Path


def test_project_structure():

    project_root = Path(__file__).resolve().parent.parent

    required_files = [
        # Application configuration
        "app/main.py",
        "app/config.py",

        # API
        "app/routers/estimations.py",

        # Pydantic schemas
        "app/schemas/estimation_form.py",
        "app/schemas/form_project_plan.py",
        "app/schemas/project_plan.py",

        # Versioned prompt templates
        "app/prompts/__init__.py",
        "app/prompts/loader.py",
        "app/prompts/estimation/v1/system.j2",
        "app/prompts/estimation/v1/structured_system.j2",
        "app/prompts/estimation/v1/user.j2",
        "app/prompts/estimation/v1/examples.j2",

        # Application services
        "app/services/llm_service.py",
        "app/services/estimation_calculator.py",
        "app/services/evaluation.py",
        "app/services/pricing.py",
        "app/services/form_estimation.py",
        "app/services/form_estimation_renderer.py",

        # Frontend
        "streamlit_app.py",

        # Project configuration
        "pyproject.toml",
        "uv.lock",
        ".env.example",
        ".gitignore",
        "README.md",
    ]

    for file in required_files:

        assert (project_root / file).is_file(), (
            f"Missing required file: {file}"
        )
