from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class DocumentCreate(BaseModel):
    title: str = Field(..., min_length=2)
    source_type: Literal["design_system", "content_guideline", "component_spec", "ux_research", "accessibility", "release_note"]
    tags: list[str] = []
    content: str = Field(..., min_length=20)


class DocumentOut(BaseModel):
    id: int
    title: str
    source_type: str
    tags: list[str]
    chunk_count: int
    created_at: datetime | None = None


class RetrieveRequest(BaseModel):
    query: str = Field(..., min_length=3)
    top_k: int = Field(5, ge=1, le=12)


class RetrievedContext(BaseModel):
    chunk_id: str
    document_id: int
    document_title: str
    source_type: str
    score: float
    text: str
    citation: str


class RetrieveResponse(BaseModel):
    query: str
    results: list[RetrievedContext]


class DesignChangeRequest(BaseModel):
    title: str = Field(..., min_length=3)
    change_request: str = Field(..., min_length=10)
    target_area: str = Field("design system", min_length=2)
    user_segment: str = "all users"
    priority: Literal["low", "medium", "high", "urgent"] = "medium"
    constraints: str = ""


class WorkflowStep(BaseModel):
    name: str
    status: Literal["completed", "warning", "failed"]
    details: str


class ComponentImpact(BaseModel):
    component: str
    change_type: str
    reason: str
    confidence: float = Field(..., ge=0, le=1)


class ImplementationTask(BaseModel):
    title: str
    owner: str
    effort: Literal["S", "M", "L"]
    details: str


class GovernanceResult(BaseModel):
    passed: bool
    warnings: list[str]
    required_reviews: list[str]


class CostEstimate(BaseModel):
    estimated_prompt_tokens: int
    estimated_completion_tokens: int
    estimated_cost_usd: float
    note: str


class EvalSummary(BaseModel):
    schema_valid: bool
    context_grounded: bool
    includes_accessibility_checks: bool
    includes_rollout_plan: bool
    score: int = Field(..., ge=0, le=100)
    missing_items: list[str]


class ModelMetadata(BaseModel):
    provider: str
    workflow_version: str
    used_rag: bool
    retrieved_context_count: int


class DesignPlan(BaseModel):
    summary: str
    impacted_components: list[ComponentImpact]
    content_updates: list[str]
    token_updates: list[str]
    implementation_tasks: list[ImplementationTask]
    acceptance_checks: list[str]
    risks: list[str]
    rollout_plan: list[str]


class DesignChangeResponse(BaseModel):
    id: int | None = None
    title: str
    status: Literal["completed", "warning", "failed"]
    created_at: datetime | None = None
    workflow_steps: list[WorkflowStep]
    retrieved_context: list[RetrievedContext]
    design_plan: DesignPlan
    governance_result: GovernanceResult
    cost_estimate: CostEstimate
    eval_summary: EvalSummary
    model_metadata: ModelMetadata


class WorkflowRunOut(BaseModel):
    id: int
    title: str
    target_area: str
    priority: str
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class EvalCaseResult(BaseModel):
    name: str
    score: int
    retrieval_hit: bool
    schema_valid: bool
    governance_passed: bool
    missing_items: list[str]


class EvalRunResponse(BaseModel):
    total_cases: int
    average_score: float
    results: list[EvalCaseResult]

