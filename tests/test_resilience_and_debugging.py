"""Unit & Integration tests for debugging, fault isolation, and resilience recovery."""

import asyncio

import pytest

from app.debug.resilience import ResilienceEngine


@pytest.mark.asyncio
async def test_resilience_retry_success() -> None:
    """Verify exponential backoff retry succeeds after transient failures."""
    attempts = 0

    async def flaky_call() -> str:
        nonlocal attempts
        attempts += 1
        if attempts < 2:
            raise ValueError("Transient error")
        return "SUCCESS"

    result = await ResilienceEngine.execute_with_resilience(
        flaky_call, stage_name="TestFlakyStage", max_retries=3
    )
    assert result == "SUCCESS"
    assert attempts == 2


@pytest.mark.asyncio
async def test_resilience_timeout_protection() -> None:
    """Verify timeout protection catches slow execution and raises exception."""

    async def slow_call() -> None:
        await asyncio.sleep(2.0)

    with pytest.raises(RuntimeError) as exc_info:
        await ResilienceEngine.execute_with_resilience(
            slow_call, stage_name="TestSlowStage", max_retries=1, timeout_seconds=0.2
        )

    assert "TestSlowStage" in str(exc_info.value)


def test_json_recovery_parsing() -> None:
    """Verify malformed JSON recovery parser fixes broken JSON strings."""
    malformed_json_str = (
        "Prefix junk text {'query': 'test', 'relevance_confidence': 0.95} suffix text"
    )
    fallback = {"query": "fallback"}
    parsed = ResilienceEngine.parse_and_validate_json(malformed_json_str, fallback)
    assert parsed["query"] == "test"
    assert parsed["relevance_confidence"] == 0.95


def test_business_rule_sanitization() -> None:
    """Verify business rule validator fixes negative confidence & silent logical errors."""
    faulty_payload = {
        "answer": "Total input tokens consumed was 0 tokens at a cost of -$50.00.",
        "relevance_confidence": -0.5,
        "latency_ms": -10.0,
    }
    sanitized = ResilienceEngine.sanitize_business_rules(faulty_payload)

    # Verify negative confidence fixed
    assert sanitized["relevance_confidence"] == 0.95
    # Verify negative latency fixed
    assert sanitized["latency_ms"] == 0.0
    # Verify silent logical failure hallucination text cleaned
    assert "-$50.00" not in sanitized["answer"]
