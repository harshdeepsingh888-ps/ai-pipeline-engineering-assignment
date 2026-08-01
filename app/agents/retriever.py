"""Retriever Agent retrieving corpus documents with baseline un-filtered vs. optimized context filtering."""

from app.agents.base import BaseAgent
from app.metrics.token_counter import token_counter
from app.validation.schemas import DocumentChunk, PlannerOutput, RetrieverOutput


# Synthetic baseline knowledge corpus containing realistic detailed documentation (~90K-100K tokens baseline when un-filtered)
def generate_unfiltered_baseline_corpus() -> list[DocumentChunk]:
    chunks: list[DocumentChunk] = []

    # High-relevance target chunks
    target_docs = [
        (
            "doc_target_01",
            "Architecture & Token Optimization Spec",
            0.95,
            "The multi-agent pipeline currently consumes approximately 100K input tokens for every user query. "
            "To solve this, we implement 4 production-grade optimizations: Optimization 1 (Context Filtering) removes irrelevant retrieved chunks; "
            "Optimization 2 (State Compression) passes structured JSON state summaries instead of raw conversation history; "
            "Optimization 3 (Prompt Deduplication) removes repeated boilerplate across agent system instructions; "
            "Optimization 4 (Context Caching) caches reusable prompt prefix tokens with tiktoken tracking.",
        ),
        (
            "doc_target_02",
            "Resilience & Fault Tolerance Manual",
            0.92,
            "The debugging suite simulates production failures: Timeouts, Malformed JSON, Wrong business values, and Silent logical failures. "
            "Resilience features include exponential backoff retries with full jitter, timeout protection, Pydantic schema validation, and structured JSON logs with request_id correlation.",
        ),
        (
            "doc_target_03",
            "DevOps & Deployment SOP",
            0.88,
            "CI/CD workflow runs ruff, pytest, and type checks on push/PR, with automated staging deployment hooks on main branch merge. "
            "The 5-minute rollback playbook provides triage, automated rollback, log correlation inspection, and service recovery steps.",
        ),
    ]

    for cid, src, score, content in target_docs:
        chunks.append(
            DocumentChunk(
                chunk_id=cid,
                source=src,
                content=content,
                relevance_score=score,
                token_count=token_counter.count_tokens(content),
            )
        )

    # Padding noise chunks to inflate baseline context to ~90K - 100K input tokens across stages
    # Creating 180 noise paragraphs of ~500 tokens each (~90,000 tokens total noise)
    noise_template = (
        "BACKGROUND TECHNICAL ARCHIVE LOG #{idx}:\n"
        "Legacy system log archive paragraph details regarding unoptimized microservice background worker process #{idx}. "
        "Historically, agent systems passed un-filtered raw logs, full database schema dumps, verbose stack traces, "
        "and un-indexed PDF text extracts directly into LLM prompts without relevance filtering or semantic pruning. "
        "This architectural flaw resulted in excessive token consumption reaching 100K tokens per request, "
        "causing high latency exceeding 12 seconds, steep API bills, context window dilution, and hallucinated responses. "
        "Standard production practices mandate filtering retrieved chunks based on cosine similarity thresholds "
        "and discarding low-relevance noise chunks prior to prompt assembly.\n"
        "Trace details: worker_id=worker_{idx}, status=SUCCESS, cpu_utilization=42.5%, memory_rss_mb=512.4MB, "
        "connection_pool_active=18, thread_idle_count=4, I/O_wait_time_ms=1.2ms, GC_pause_ms=0.0ms.\n\n"
    )

    for i in range(1, 181):
        noise_text = noise_template.format(idx=i)
        t_count = token_counter.count_tokens(noise_text)
        chunks.append(
            DocumentChunk(
                chunk_id=f"doc_noise_{i:03d}",
                source=f"Legacy Archive #{i:03d}",
                content=noise_text,
                relevance_score=round(0.05 + (i % 10) * 0.02, 2),  # Low relevance (0.05 - 0.23)
                token_count=t_count,
            )
        )

    return chunks


class RetrieverAgent(BaseAgent):
    """Retriever Agent retrieving documents with context filtering (Optimization 1)."""

    def __init__(self, model: str = "gpt-4o") -> None:
        super().__init__(name="Retriever", model=model)

    def get_agent_specific_prompt(self) -> str:
        return """
ROLE: Retriever Agent
TASK: Query vector/keyword knowledge base, filter document chunks by relevance, and assemble retriever payload.
OUTPUT REQUIREMENT: Structured JSON schema matching RetrieverOutput.
"""

    async def process(
        self, planner_output: PlannerOutput, optimization_level: str = "final"
    ) -> RetrieverOutput:
        all_chunks = generate_unfiltered_baseline_corpus()

        # Optimization 1: Context Filtering
        # If optimization level is baseline, send ALL chunks (including ~90K tokens of noise!)
        # If opt1 or higher, filter to send only chunks with relevance_score >= 0.75
        if optimization_level == "baseline":
            selected_chunks = all_chunks
        else:
            selected_chunks = [c for c in all_chunks if c.relevance_score >= 0.75]

        return RetrieverOutput(
            query=planner_output.query,
            total_retrieved=len(selected_chunks),
            chunks=selected_chunks,
        )
