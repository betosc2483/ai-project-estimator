
# ============================================================
# AI Project Estimator - Structured Form Project Plan
# ============================================================
# Defines the structured LLM output for versioned estimations.
#
# Main responsibilities:
# - Group project tasks into phases.
# - Define estimated development effort.
# - Capture project risks and assumptions.
# - Capture missing requirements.
#
# Financial calculations are handled separately by Python.
# ============================================================

from pydantic import BaseModel, Field

from app.schemas.project_plan import TaskEstimate


# ============================================================
# Project phase schema
# ============================================================

class PhaseEstimate(BaseModel):
    name: str = Field(min_length=1)
    duration_weeks: float = Field(gt=0)
    tasks: list[TaskEstimate] = Field(min_length=1)
    assumptions: list[str]


# ============================================================
# Structured project plan
# ============================================================

class FormProjectPlan(BaseModel):
    title: str = Field(min_length=1)
    summary: str = Field(min_length=1)
    phases: list[PhaseEstimate] = Field(min_length=1)
    recommended_team: list[str]
    risks: list[str]
    assumptions: list[str]
    missing_information: list[str]
