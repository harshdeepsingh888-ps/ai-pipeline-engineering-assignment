# AI Pipeline Engineering Assignment

> A production-grade multi-agent AI pipeline demonstrating token optimization, debugging under failure, resilience engineering, and CI/CD practices.

![Python](https://img.shields.io/badge/Python-3.12-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688.svg)
![Pytest](https://img.shields.io/badge/Pytest-15%2F15%20Passing-success)
![Ruff](https://img.shields.io/badge/Lint-Ruff-black)
![MyPy](https://img.shields.io/badge/Type%20Checking-MyPy-blue)
![CI](https://img.shields.io/badge/CI-GitHub%20Actions-success)

---

## Overview

This repository was built as a solution to an engineering assignment focused on **cost-aware AI systems, debugging under failure, and deployment discipline**.

The project simulates a production-style multi-agent AI pipeline where multiple agents collaborate to answer a user query. The baseline implementation intentionally consumes excessive prompt tokens (~85K tokens per request), after which several production-oriented optimizations are introduced to dramatically reduce cost and latency while preserving answer quality.

Beyond optimization, the project also demonstrates engineering practices expected in modern AI systems, including:

- Fault injection and resilience testing
- Structured logging
- Schema validation
- Automated testing
- GitHub Actions CI/CD
- Deployment documentation
- Production rollback strategy

The goal is not simply to build an AI workflow, but to demonstrate **software engineering practices around AI systems**.

---

# Engineering Highlights

- Multi-Agent AI Pipeline
- Real token counting using `tiktoken`
- **97.6% token reduction**
- **100% fact recall preserved**
- Context Filtering
- State Compression
- Prompt Deduplication
- Context Cache
- Fault Injection Framework
- Exponential Backoff with Full Jitter
- Structured JSON Logging
- Pydantic Validation
- FastAPI REST API
- GitHub Actions CI
- Docker Support
- Comprehensive Pytest Suite

---

# Architecture

```
                           User Query
                                │
                                ▼
                    +----------------------+
                    |   Planner Agent      |
                    +----------------------+
                                │
                                ▼
                    +----------------------+
                    |  Retriever Agent     |
                    +----------------------+
                                │
                                ▼
                    +----------------------+
                    |  Research Agent      |
                    +----------------------+
                                │
                                ▼
                    +----------------------+
                    |   Answer Agent       |
                    +----------------------+
                                │
                                ▼
                 +-------------------------------+
                 | Validation & Quality Layer    |
                 +-------------------------------+
                                │
                                ▼
                         Final Response
```

---

# Optimization Pipeline

```
Baseline Pipeline

User Query
      │
      ▼
100K Token Context
      │
      ▼
Planner
      │
      ▼
Retriever
      │
      ▼
Research
      │
      ▼
Answer

↓

Optimized Pipeline

User Query
      │
      ▼
Relevant Context Only
      │
      ▼
Compressed State
      │
      ▼
Deduplicated Prompt
      │
      ▼
Cached Context
      │
      ▼
Answer
```

---

# Assignment Objectives

This project addresses all three parts of the engineering assignment.

## Part 1 — Token Optimization

Implemented four production-oriented optimization strategies:

1. Context Filtering
2. State Compression
3. Prompt Deduplication
4. Context Caching

Each optimization is measured using real `tiktoken` token counts and compared against the baseline implementation.

---

## Part 2 — Debugging

The repository includes a fault simulator capable of injecting multiple production failure modes:

- Timeouts
- Malformed JSON
- Invalid business values
- Silent logical failures

The debugging workflow demonstrates structured logging, retries, validation, and fault isolation.

---

## Part 3 — CI/CD

The repository includes:

- GitHub Actions workflow
- Ruff linting
- MyPy type checking
- Pytest automation
- Docker support
- Deployment documentation
- Secret management guide
- Rollback playbook

---

# Repository Structure

```
ai-pipeline-engineering-assignment/

├── app/
│   ├── agents/
│   ├── debug/
│   ├── logging/
│   ├── metrics/
│   ├── pipeline/
│   └── validation/
│
├── tests/
│
├── scripts/
│
├── docs/
│
├── .github/
│
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
├── requirements.txt
└── README.md
```

---

# Technology Stack

| Category | Technologies |
|-----------|--------------|
| Language | Python 3.12 |
| API | FastAPI |
| Validation | Pydantic v2 |
| Token Counting | tiktoken |
| Testing | Pytest |
| Linting | Ruff |
| Static Analysis | MyPy |
| CI/CD | GitHub Actions |
| Containerization | Docker |
| Logging | Structured JSON Logging |

# Assignment Requirements Mapping

The project was built specifically to address all three sections of the engineering assignment.

| Assignment Requirement | Implementation |
|------------------------|----------------|
| Token Optimization | Context Filtering, State Compression, Prompt Deduplication, Context Caching |
| Cost Reduction | Real token counting using `tiktoken` with cost estimation |
| Quality Preservation | Fact Recall Evaluation |
| Debugging | Fault Injection, Retry Logic, Validation, Structured Logging |
| CI/CD | GitHub Actions |
| Deployment | Docker & FastAPI |
| Secrets Management | Environment Variables & Documentation |
| Rollback Strategy | Production Rollback Playbook |

---

# Token Optimization

The baseline pipeline intentionally forwards excessive context to downstream agents, resulting in high prompt cost and latency.

The optimized pipeline introduces four production-oriented improvements.

## Optimization 1 — Context Filtering

Instead of forwarding every retrieved document, only the most relevant chunks are selected.

### Benefits

- Reduces prompt size
- Lowers latency
- Decreases API cost
- Preserves relevant information

---

## Optimization 2 — State Compression

Intermediate agent outputs are converted into structured summaries rather than forwarding complete conversation history.

### Benefits

- Smaller prompts
- Cleaner context
- Reduced redundancy
- Better maintainability

---

## Optimization 3 — Prompt Deduplication

Repeated system instructions are removed from every agent prompt.

Instead of repeating the same prompt boilerplate across multiple stages, instructions are centralized.

### Benefits

- Lower token usage
- Cleaner prompts
- Easier maintenance

---

## Optimization 4 — Context Cache

Previously processed context is cached using SHA-256 hash keys.

Repeated requests reuse cached context instead of rebuilding prompts.

### Benefits

- Faster repeated requests
- Lower token cost
- Better scalability

---

# Benchmark Results

All benchmark numbers were generated using the real `tiktoken` tokenizer.

No benchmark values are manually estimated.

## Token Usage Comparison

| Pipeline Stage | Baseline | Optimized |
|---------------|---------:|----------:|
| Planner | 289 | 215 |
| Retriever | 41,817 | 523 |
| Research | 42,415 | 701 |
| Answer | 681 | 607 |
| **Total** | **85,202** | **2,046** |

---

## Overall Improvements

| Metric | Result |
|---------|-------:|
| Token Reduction | **97.6%** |
| Tokens Saved | **83,156** |
| Cost Reduction | **97.57%** |
| Fact Recall | **100%** |

---

# Cost Comparison

| Version | Estimated Cost |
|----------|---------------:|
| Baseline | $0.5299 |
| Optimized | $0.0129 |

The optimized pipeline dramatically reduces operational cost while maintaining answer quality.

---

# Quality Evaluation

Reducing token usage alone is not sufficient.

The optimized pipeline is evaluated against expected ground-truth facts.

Evaluation includes:

- Fact Recall
- Response Validation
- Business Rule Validation

The optimized pipeline preserves **100% fact recall** while reducing prompt size by nearly **98%**.

---

# Debugging & Fault Tolerance

Real AI systems fail in many ways beyond simple exceptions.

This project includes an intentional fault injection framework for testing resilience.

## Simulated Failure Modes

- Request Timeout
- Malformed JSON
- Invalid Business Values
- Silent Logical Failure

---

# Recovery Strategy

Every failure passes through a resilience layer implementing:

- Structured logging
- Retry logic
- Exponential backoff
- Full jitter
- Schema validation
- Business rule validation

This allows failures to be isolated, diagnosed, and recovered predictably.

---

# Structured Logging

Every pipeline execution produces structured JSON logs containing:

- Request ID
- Pipeline Stage
- Execution Time
- Retry Count
- Model Name
- Error Information

Example:

```json
{
  "request_id": "...",
  "stage": "Retriever",
  "duration_ms": 91,
  "model": "gpt-4o",
  "retries": 1
}
```

Structured logs make production debugging significantly easier than plain text logs.

---

# Stress Testing

The repository includes a concurrent stress testing utility.

Example metrics:

| Metric | Result |
|---------|--------|
| Requests | 50 |
| Success Rate | 96% |
| Average Latency | 306 ms |
| Median Latency | 86 ms |
| P95 | 120 ms |
| P99 | 11,060 ms (Injected Timeout) |

These metrics demonstrate the resilience layer under simulated production failures.

---

# Validation Layer

The pipeline validates every agent response using Pydantic models.

Validation includes:

- Schema Validation
- Type Validation
- Business Rule Validation
- Response Sanitization

Malformed outputs never silently propagate through the pipeline.

---

# Reliability Features

- Timeout Protection
- Retry Engine
- Exponential Backoff
- Full Jitter
- Structured Logging
- Fault Injection
- Pydantic Validation
- Business Rule Validation
- Context Cache
- Token Metrics
- Benchmark CLI
- Stress Test CLI

# Getting Started

## Prerequisites

Before running the project, ensure the following are installed:

- Python 3.12+
- Git
- pip
- Docker *(Optional)*

---

# Installation

Clone the repository:

```bash
git clone https://github.com/harshdeepsingh888-ps/ai-pipeline-engineering-assignment.git

cd ai-pipeline-engineering-assignment
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it.

### Windows

```powershell
.venv\Scripts\activate
```

### Linux / macOS

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

# Environment Variables

Create a local environment file.

```bash
cp .env.example .env
```

Example:

```env
LLM_API_KEY=
LOG_LEVEL=INFO
```

No secrets are committed to the repository.

---

# Running the Application

Launch the FastAPI server:

```bash
uvicorn app.main:app --reload
```

The API will be available at:

```
http://localhost:8000
```

Interactive API documentation:

```
http://localhost:8000/docs
```

---

# Running the Test Suite

Run all automated tests:

```bash
pytest
```

Current Status

```
15 / 15 Tests Passing
```

---

# Static Analysis

Run Ruff

```bash
ruff check .
```

Run MyPy

```bash
mypy app
```

Both should complete without errors.

---

# Benchmark

Generate the optimization report:

```bash
python scripts/run_benchmark.py
```

The script reports:

- Token Usage
- Cost Comparison
- Optimization Results
- Quality Metrics

---

# Stress Test

Run the resilience benchmark:

```bash
python scripts/stress_test.py
```

The stress test measures:

- Throughput
- Success Rate
- Latency
- Timeout Recovery
- Retry Behaviour

---

# Docker

Build the container:

```bash
docker build -t ai-pipeline .
```

Run:

```bash
docker-compose up --build
```

---

# CI/CD

GitHub Actions automatically performs:

- Ruff
- MyPy
- Pytest
- Benchmark Verification

On every push and pull request.

The workflow is located in:

```
.github/workflows/ci.yml
```

---

# Secrets Management

Secrets are **never** committed to source control.

Development uses:

```
.env
```

Repository includes:

```
.env.example
```

CI/CD secrets are expected to be configured using GitHub Secrets.

See:

```
docs/secrets_management.md
```

---

# Production Rollback

A deployment rollback strategy is included.

Topics covered:

- Incident Detection
- Immediate Response
- Deployment Rollback
- Verification
- Recovery

See:

```
docs/rollback_playbook.md
```

---

# Documentation

| Document | Description |
|-----------|-------------|
| README.md | Project overview |
| docs/interview_qa.md | Interview preparation |
| docs/secrets_management.md | Secret handling strategy |
| docs/rollback_playbook.md | Production rollback guide |

---

# Project Structure

```
ai-pipeline-engineering-assignment/

app/
│
├── agents/
│     Planner
│     Retriever
│     Researcher
│     Answer
│
├── debug/
│
├── logging/
│
├── metrics/
│
├── pipeline/
│
└── validation/

tests/

scripts/

docs/

.github/

Dockerfile

docker-compose.yml

README.md
```

---

# Design Principles

The project emphasizes practical software engineering practices.

- Separation of Concerns
- SOLID Principles
- Dependency Injection
- Type Safety
- Reproducible Benchmarks
- Observability
- Testability
- Maintainability
- Production Readiness

# Future Improvements

While the current implementation fulfills the assignment requirements, several enhancements would make the system closer to a production AI platform.

## AI Improvements

- Integrate OpenAI, Gemini, Claude, or other production LLM providers
- Replace heuristic retrieval with semantic vector search
- Add embedding generation pipelines
- Introduce semantic response evaluation (RAGAS / G-Eval)
- Support streaming responses
- Multi-model routing based on task complexity

---

## Infrastructure Improvements

- Redis-based distributed context cache
- Background task processing with Celery
- Kubernetes deployment
- Horizontal autoscaling
- Prometheus metrics
- Grafana dashboards

---

## Reliability Improvements

- Circuit Breaker pattern
- Dead Letter Queue
- Rate Limiting
- Request Queueing
- Distributed Tracing
- OpenTelemetry Integration

---

## Security Improvements

- JWT Authentication
- API Rate Limiting
- OAuth Integration
- Secret Rotation Automation
- Audit Logging

---

# Lessons Learned

Developing this project reinforced several engineering principles beyond simply building an AI workflow.

## Cost Optimization Matters

Large Language Models are expensive at scale. Reducing unnecessary context significantly lowers operational cost while improving latency.

---

## Reliability Is More Important Than Happy Paths

Real-world AI systems must handle malformed responses, upstream failures, and inconsistent outputs gracefully. Building resilient recovery mechanisms is as important as generating correct answers.

---

## Observability Enables Faster Debugging

Structured logging, correlation IDs, and measurable benchmarks make diagnosing failures significantly easier than relying on console output alone.

---

## Validation Prevents Silent Failures

Schema validation and business rule enforcement ensure that incorrect or malformed model responses do not silently propagate through downstream components.

---

## Engineering Is About Trade-offs

Every optimization introduces trade-offs between cost, latency, complexity, and maintainability. Measuring those trade-offs is essential for building production-quality systems.

---

# Repository Statistics

| Metric | Value |
|----------|------:|
| Language | Python 3.12 |
| API Framework | FastAPI |
| Test Framework | Pytest |
| Static Analysis | Ruff + MyPy |
| Containerization | Docker |
| CI/CD | GitHub Actions |
| Agent Types | 4 |
| Token Reduction | **97.6%** |
| Fact Recall | **100%** |
| Tests Passing | **15 / 15** |

---

# Interview Discussion Topics

This repository demonstrates practical engineering concepts including:

- Multi-Agent AI Systems
- Token Optimization
- Prompt Engineering
- Context Management
- Cost Optimization
- Fault Injection
- Resilience Engineering
- Structured Logging
- Validation Pipelines
- Software Testing
- CI/CD Automation
- Docker
- Production Deployment
- Rollback Planning
- Software Architecture

Detailed interview preparation is available in:

```
docs/interview_qa.md
```

---

# Acknowledgements

This project was developed as part of a technical engineering assignment focused on evaluating practical software engineering skills in modern AI systems.

The implementation emphasizes measurable optimization, maintainable architecture, resilience under failure, and production-oriented engineering practices.

---

# License

This repository is intended for educational and portfolio purposes.

---

# Author

**Harshdeep Singh**

B.Tech Information Technology Student

Backend & AI Systems Enthusiast

GitHub:
https://github.com/harshdeepsingh888-ps

LinkedIn:
https://www.linkedin.com/in/harshdeep-singh-073b02320/

---

> *Good software isn't judged only by whether it works—it is judged by how reliably it works, how efficiently it scales, and how maintainable it remains over time.*