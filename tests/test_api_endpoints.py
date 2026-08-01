"""Integration tests for FastAPI REST API endpoints."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint() -> None:
    """Verify /health returns HTTP 200 and healthy status."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "model" in data


def test_query_endpoint_final_optimization() -> None:
    """Verify /query endpoint with final optimization level."""
    payload = {
        "query": "What optimizations reduce token counts in multi-agent pipelines?",
        "optimization_level": "final",
        "expected_facts": ["100K input tokens baseline", "Context filtering"],
    }
    response = client.post("/query", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "SUCCESS"
    assert data["pipeline_mode"] == "final"
    assert "result" in data
    assert "metrics" in data
    assert data["metrics"]["total_tokens"] < 5000


def test_query_endpoint_baseline() -> None:
    """Verify /query endpoint with baseline unoptimized mode."""
    payload = {
        "query": "Baseline query test.",
        "optimization_level": "baseline",
    }
    response = client.post("/query", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["pipeline_mode"] == "baseline"
    assert data["metrics"]["total_tokens"] >= 80000


def test_benchmark_endpoint() -> None:
    """Verify /benchmark endpoint runs end-to-end benchmark suite."""
    response = client.post("/benchmark")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "SUCCESS"
    assert "benchmark_summary" in data
    assert "baseline" in data["benchmark_summary"]
    assert "final" in data["benchmark_summary"]


def test_metrics_endpoint() -> None:
    """Verify /metrics endpoint returns cache statistics."""
    response = client.get("/metrics")
    assert response.status_code == 200
    data = response.json()
    assert "cache_hits" in data
    assert "cache_misses" in data
