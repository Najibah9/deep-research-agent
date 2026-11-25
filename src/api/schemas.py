"""Module 4 (M4): Pydantic request and response schemas for FastAPI service."""
from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field


class ResearchRequest(BaseModel):
    topic: str = Field(
        ...,
        min_length=3,
        examples=["Model Context Protocol architecture and benefits"],
        description="The topic or question for the agent to investigate deeply."
    )


class ResearchSubmitResponse(BaseModel):
    task_id: str = Field(description="Unique UUID tracking this research task.")
    status: str = Field(description="Current task status (queued, running, completed, failed).")
    message: str = Field(description="Human-readable status summary.")


class ReportResultResponse(BaseModel):
    task_id: str
    status: str
    topic: str
    sub_questions: List[str] = Field(default_factory=list)
    current_step: Optional[str] = None
    step_message: Optional[str] = None
    final_report: Optional[str] = None
    sources: List[Dict[str, str]] = Field(default_factory=list)
    elapsed_seconds: Optional[float] = None
    error: Optional[str] = None


class HealthResponse(BaseModel):
    status: str = "ok"
    service: str = "deep-research-agent"
    version: str = "1.0.0"
