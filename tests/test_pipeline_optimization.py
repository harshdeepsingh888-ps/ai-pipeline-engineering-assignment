"""Pipeline tests verifying token reduction across Baseline and 4 Optimization tiers."""

import pytest

from app.pipeline.orchestrator import pipeline_orchestrator


@pytest.mark.asyncio
async def test_baseline_vs_optimized_pipeline() -> None:
    """Verify that optimized pipeline achieves >90% token reduction vs baseline."""
    query = "Test query for pipeline optimization measurement."
    expected_facts = [
        "100K input tokens baseline",
        "Context filtering",
        "State compression",
    ]

    baseline_res = await pipeline_orchestrator.run_pipeline(
        query=query, optimization_level="baseline", expected_facts=expected_facts
    )
    final_res = await pipeline_orchestrator.run_pipeline(
        query=query, optimization_level="final", expected_facts=expected_facts
    )

    baseline_tokens = baseline_res.metrics.total_tokens
    final_tokens = final_res.metrics.total_tokens

    # Verify baseline is large (~85K-100K tokens)
    assert baseline_tokens >= 80000

    # Verify final optimized pipeline is drastically smaller (< 5000 tokens)
    assert final_tokens < 5000

    # Verify token reduction is > 90%
    reduction_pct = (baseline_tokens - final_tokens) / baseline_tokens * 100
    assert reduction_pct >= 90.0

    # Verify quality fact recall score remains high
    assert final_res.evaluation is not None
    assert final_res.evaluation.fact_recall_score >= 0.80


@pytest.mark.asyncio
async def test_optimization_tier_progression() -> None:
    """Verify progressive token reduction across opt1, opt2, opt3, and final."""
    query = "Progressive optimization tier validation query."

    opt1_res = await pipeline_orchestrator.run_pipeline(query=query, optimization_level="opt1")
    opt2_res = await pipeline_orchestrator.run_pipeline(query=query, optimization_level="opt2")
    opt3_res = await pipeline_orchestrator.run_pipeline(query=query, optimization_level="opt3")
    final_res = await pipeline_orchestrator.run_pipeline(query=query, optimization_level="final")

    # Tokens should decrease monotonically or stay equal as optimizations stack
    assert opt1_res.metrics.total_tokens >= opt2_res.metrics.total_tokens
    assert opt2_res.metrics.total_tokens >= opt3_res.metrics.total_tokens
    assert opt3_res.metrics.total_tokens >= final_res.metrics.total_tokens
