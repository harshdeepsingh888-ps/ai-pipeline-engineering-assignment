"""FastAPI web application for AI Pipeline Engineering Assignment."""

from typing import Any

from fastapi import FastAPI, HTTPException, status

from app.config import settings
from app.logging.logger import logger
from app.metrics.context_cache import context_cache
from app.pipeline.orchestrator import pipeline_orchestrator
from app.validation.schemas import PipelineQueryRequest, PipelineResponse

app = FastAPI(
    title="AI Pipeline Engineering API",
    description="Production-grade multi-agent pipeline with token optimization, fault tolerance, and quality evaluation.",
    version="1.0.0",
)


@app.get("/health", status_code=status.HTTP_200_OK)
async def health_check() -> dict[str, Any]:
    """Health check endpoint for container probes and load balancing."""
    return {
        "status": "healthy",
        "app_env": settings.APP_ENV,
        "model": settings.MODEL_NAME,
        "tiktoken_encoding": settings.TIKTOKEN_ENCODING,
    }


@app.post("/query", response_model=PipelineResponse)
async def execute_query(payload: PipelineQueryRequest) -> PipelineResponse:
    """
    Execute multi-agent pipeline query with specified optimization level.
    Levels: 'baseline', 'opt1', 'opt2', 'opt3', or 'final' (opt4).
    """
    try:
        response = await pipeline_orchestrator.run_pipeline(
            query=payload.query,
            optimization_level=payload.optimization_level,
            expected_facts=payload.expected_facts,
            enable_faults=payload.enable_faults,
        )
        return response
    except Exception as e:
        logger.error(f"Pipeline execution error: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Pipeline execution failed: {str(e)}",
        ) from e


@app.post("/benchmark")
async def run_benchmark_endpoint() -> dict[str, Any]:
    """Triggers end-to-end token benchmark execution across all optimization tiers."""
    sample_query = "What optimizations were applied to solve the 100K token pipeline problem?"
    modes = ["baseline", "opt1", "opt2", "opt3", "final"]
    results: dict[str, Any] = {}

    for mode in modes:
        res = await pipeline_orchestrator.run_pipeline(query=sample_query, optimization_level=mode)
        results[mode] = {
            "total_tokens": res.metrics.total_tokens,
            "cost_usd": res.metrics.total_cost_usd,
            "token_reduction_pct": res.metrics.token_reduction_percent,
            "fact_recall_score": (res.evaluation.fact_recall_score if res.evaluation else 1.0),
        }

    return {"status": "SUCCESS", "benchmark_summary": results}


@app.get("/metrics")
async def get_system_metrics() -> dict[str, Any]:
    """Returns context cache stats and token savings metrics."""
    return {
        "cache_hits": context_cache.hits,
        "cache_misses": context_cache.misses,
        "saved_prompt_tokens": context_cache.saved_prompt_tokens,
    }
