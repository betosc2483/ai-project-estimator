# ============================================================
# AI Project Estimator - Structured Project Plan
# ============================================================
# Defines the expected structure of LLM-generated project data.
#
# The LLM estimates effort and identifies requirements.
# Financial calculations are handled by the Calculation Engine.
# ============================================================

from pydantic import BaseModel, Field


class TaskEstimate(BaseModel):
    name: str = Field(min_length=1)
    description: str = Field(min_length=1)
    hours: int = Field(gt=0)


class ProjectPlan(BaseModel):
    title: str = Field(min_length=1)
    summary: str = Field(min_length=1)
    tasks: list[TaskEstimate] = Field(min_length=1)
    recommended_team: list[str]
    risks: list[str]
    assumptions: list[str]