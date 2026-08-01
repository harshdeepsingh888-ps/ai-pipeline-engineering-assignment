"""Unit tests for TokenCounter and cost calculation."""

from app.metrics.token_counter import token_counter


def test_token_counter_counting() -> None:
    """Verify tiktoken accurately counts tokens in standard strings."""
    text = "Hello world! This is a token optimization test for AI pipelines."
    count = token_counter.count_tokens(text)
    assert count > 0
    assert isinstance(count, int)


def test_token_counter_empty_string() -> None:
    """Verify empty string returns 0 tokens."""
    assert token_counter.count_tokens("") == 0


def test_cost_calculation() -> None:
    """Verify USD cost calculation formula."""
    # 1,000,000 input tokens at $2.50/1M + 100,000 output tokens at $10.00/1M
    cost = token_counter.calculate_cost(
        input_tokens=1_000_000,
        output_tokens=100_000,
        input_rate_per_1m=2.50,
        output_rate_per_1m=10.00,
    )
    # Expected: 2.50 + 1.00 = 3.50
    assert cost == 3.50


def test_create_stage_metric() -> None:
    """Verify stage metric generation with tiktoken counts."""
    metric = token_counter.create_stage_metric(
        stage="Planner",
        input_text="Sample input prompt text for tiktoken counting.",
        output_text="Sample output text.",
    )
    assert metric.stage == "Planner"
    assert metric.input_tokens > 0
    assert metric.output_tokens > 0
    assert metric.total_tokens == metric.input_tokens + metric.output_tokens
    assert metric.cost_usd >= 0.0
