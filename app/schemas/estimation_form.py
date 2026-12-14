
# ============================================================
# AI Project Estimator - Typed Estimation Form
# ============================================================
# Main responsibilities:
# - Define supported project types.
# - Define estimation detail levels.
# - Define supported output formats.
# - Validate project descriptions.
# - Define LLM observability metrics.
# - Define structured estimation responses.
# ============================================================

from enum import Enum

from pydantic import BaseModel, Field

from app.schemas.form_project_plan import FormProjectPlan


# ============================================================
# Supported project types
# ============================================================

class ProjectType(str, Enum):
    MOBILE_APP = "mobile_app"
    WEB_SAAS = "web_saas"
    INTERNAL_TOOL = "internal_tool"
    DATA_PIPELINE = "data_pipeline"


# ============================================================
# Estimation detail levels
# ============================================================

class DetailLevel(str, Enum):
    SUMMARY = "summary"
    MEDIUM = "medium"
    DETAILED = "detailed"


# ============================================================
# Supported output formats
# ============================================================

class OutputFormat(str, Enum):
    PHASES_TABLE = "phases_table"
    LINE_ITEMS = "line_items"
    NARRATIVE = "narrative"


# ============================================================
# Estimation request contract
# ============================================================

class EstimationRequest(BaseModel):
    description: str = Field(min_length=20, max_length=2000)
    project_type: ProjectType
    detail_level: DetailLevel
    output_format: OutputFormat


# ============================================================
# LLM observability metrics
# ============================================================

class EstimationMetrics(BaseModel):
    provider: str
    model: str
    message_id: str
    input_tokens: int
    output_tokens: int
    total_tokens: int
    latency_ms: float
    first_token_ms: float | None = None
    cost_usd: float
    stop_reason: str | None = None


# ============================================================
# Estimation response contract
# ============================================================

class EstimationResponse(BaseModel):
    text: str
    prompt_version: str
    metrics: EstimationMetrics | None = None
    plan: FormProjectPlan | None = None
    evaluation: dict | None = None


# ============================================================
# Estimation presentation contracts
# ============================================================

class EstimationRenderRequest(BaseModel):
    plan: FormProjectPlan
    detail_level: DetailLevel
    output_format: OutputFormat


class EstimationRenderResponse(BaseModel):
    text: str