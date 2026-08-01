"""Pydantic validation schemas and business rule validators."""

from typing import Any

from pydantic import BaseModel, Field, field_validator


class PipelineQueryRequest(BaseModel):
    """Incoming user request schema."""

    query: str = Field(..., min_length=3, description="User search query or instruction")
    optimization_level: str = Field(
        default="final",
        description="Optimization level: 'baseline', 'opt1', 'opt2', 'opt3', or 'final' (opt4)",
    )
    expected_facts: list[str] = Field(
        default_factory=list, description="Ground truth facts expected in answer for recall scoring"
    )
    enable_faults: bool = Field(
        default=False, description="Enable intentional fault injection for debugging tests"
    )


class PlanStep(BaseModel):
    """Individual plan step model."""

    step_number: int = Field(..., ge=1)
    description: str
    target_component: str


class PlannerOutput(BaseModel):
    """Planner Agent structured state output."""

    query: str
    intent: str
    steps: list[PlanStep]
    keywords: list[str]


class DocumentChunk(BaseModel):
    """Retrieved document chunk model."""

    chunk_id: str
    source: str
    content: str
    relevance_score: float = Field(..., ge=0.0, le=1.0)
    token_count: int = Field(..., ge=0)


class RetrieverOutput(BaseModel):
    """Retriever Agent output model."""

    query: str
    total_retrieved: int
    chunks: list[DocumentChunk]


class ResearchSummary(BaseModel):
    """Research synthesis structured state output."""

    core_findings: list[str]
    entities_extracted: list[str]
    numerical_facts: dict[str, float]
    confidence_score: float = Field(..., ge=0.0, le=1.0)


class AnswerOutput(BaseModel):
    """Answer Agent final response model with business rule validation."""

    query: str
    answer: str
    cited_sources: list[str]
    relevance_confidence: float = Field(..., ge=0.0, le=1.0)
    facts_covered: list[str]
    latency_ms: float = Field(default=0.0, ge=0.0)

    @field_validator("relevance_confidence")
    @classmethod
    def validate_confidence(cls, v: float) -> float:
        """Business rule: confidence must be between 0.0 and 1.0."""
        if not (0.0 <= v <= 1.0):
            raise ValueError("Confidence score must be strictly between 0.0 and 1.0")
        return v

    @field_validator("answer")
    @classmethod
    def validate_non_empty_answer(cls, v: str) -> str:
        """Business rule: answer must not be empty or blank."""
        if not v or not v.strip():
            raise ValueError("Generated answer cannot be empty")
        return v


class StageTokenMetric(BaseModel):
    """Token metrics for an individual pipeline stage."""

    stage: str
    input_tokens: int
    output_tokens: int
    total_tokens: int
    cost_usd: float


class PipelineMetricsReport(BaseModel):
    """Complete token & cost metrics report for a pipeline run."""

    pipeline_mode: str
    stage_metrics: list[StageTokenMetric]
    total_input_tokens: int
    total_output_tokens: int
    total_tokens: int
    total_cost_usd: float
    saved_tokens_vs_baseline: int = 0
    token_reduction_percent: float = 0.0
    cost_reduction_percent: float = 0.0


class EvaluationReport(BaseModel):
    """Quality evaluation report comparing recall and accuracy."""

    query: str
    pipeline_mode: str
    total_expected_facts: int
    matched_facts: list[str]
    missing_facts: list[str]
    fact_recall_score: float = Field(..., ge=0.0, le=1.0)
    answer_validation_passed: bool
    evaluation_score: float = Field(..., ge=0.0, le=1.0)
    tradeoff_notes: str


class PipelineResponse(BaseModel):
    """Final API response wrapper."""

    request_id: str
    status: str
    pipeline_mode: str
    result: AnswerOutput
    metrics: PipelineMetricsReport
    evaluation: EvaluationReport | None = None
    debug_metadata: dict[str, Any] = Field(default_factory=dict)
