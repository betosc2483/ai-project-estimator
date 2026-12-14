
# ============================================================
# AI Project Estimator - Prompt Loader
# ============================================================
# Loads and renders versioned Jinja2 prompt templates.
#
# Main responsibilities:
# - Locate prompt templates.
# - Configure the Jinja2 environment.
# - Resolve the requested prompt version.
# - Convert typed request parameters into template variables.
# - Render separate system and user prompts.
#
# No LLM calls are required for prompt rendering.
# ============================================================

from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from app.schemas.estimation_form import EstimationRequest


# ============================================================
# Template directory and Jinja2 configuration
# ============================================================

PROMPTS_DIR = Path(__file__).parent

_env = Environment(
    loader=FileSystemLoader(PROMPTS_DIR),
    undefined=StrictUndefined,
    trim_blocks=True,
    lstrip_blocks=True,
    keep_trailing_newline=False,
)


# ============================================================
# Versioned estimation prompt rendering
# ============================================================

def render_estimation_prompt(
    request: EstimationRequest,
    version: str = "v1",
) -> tuple[str, str]:

    # Load templates for the selected version
    system_template = _env.get_template(
        f"estimation/{version}/system.j2"
    )

    user_template = _env.get_template(
        f"estimation/{version}/user.j2"
    )

    # Convert typed request parameters into template context
    context = {
        "description": request.description,
        "project_type": request.project_type.value,
        "detail_level": request.detail_level.value,
        "output_format": request.output_format.value,
    }

    # Render system and user prompts independently
    system_prompt = system_template.render(**context)
    user_prompt = user_template.render(**context)

    # Return both rendered prompts
    return system_prompt, user_prompt


# ============================================================
# Structured estimation prompt rendering
# ============================================================

def render_structured_estimation_prompt(
    request: EstimationRequest,
    version: str = "v1",
) -> tuple[str, str]:

    system_template = _env.get_template(
        f"estimation/{version}/structured_system.j2"
    )

    user_template = _env.get_template(
        f"estimation/{version}/user.j2"
    )

    system_prompt = system_template.render(
        project_type=request.project_type.value,
    )

    user_prompt = user_template.render(
        description=request.description,
    )

    return system_prompt, user_prompt
