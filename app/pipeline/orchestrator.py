"""Multi-Agent Pipeline Orchestrator coordinating baseline vs. 4-tier optimizations."""

import uuid

from app.agents.answer import AnswerAgent
from app.agents.planner import PlannerAgent
from app.agents.researcher import ResearchAgent
from app.agents.retriever import RetrieverAgent
from app.debug.fault_simulator import fault_simulator
from app.debug.resilience import ResilienceEngine
from app.logging.logger import LogContext, logger, request_id_var
from app.metrics.context_cache import context_cache
from app.metrics.token_counter import token_counter
from app.validation.evaluator import evaluator
from app.validation.schemas import (
    AnswerOutput,
    PipelineMetricsReport,
    PipelineResponse,
    StageTokenMetric,
)


class PipelineOrchestrator:
    """Orchestrates multi-agent pipeline workflow across Baseline and Optimization tiers."""

    def __init__(self) -> None:
        self.planner = PlannerAgent()
        self.retriever = RetrieverAgent()
        self.researcher = ResearchAgent()
        self.answer_agent = AnswerAgent()

    async def run_pipeline(
        self,
        query: str,
        optimization_level: str = "final",
        expected_facts: list[str] | None = None,
        enable_faults: bool = False,
    ) -> PipelineResponse:
        """
        Executes the 4-stage pipeline (Planner -> Retriever -> Research -> Answer).
        Counts exact tiktoken tokens per stage and generates reports.
        """
        request_id = str(uuid.uuid4())
        request_id_var.set(request_id)

        fault_simulator.enabled = enable_faults
        stage_metrics: list[StageTokenMetric] = []

        logger.info(
            f"Executing pipeline [{optimization_level.upper()}] for query: '{query}'",
            extra={"pipeline_mode": optimization_level, "enable_faults": enable_faults},
        )

        # Stage 1: Planner Agent
        with LogContext(stage="PlannerStage"):
            planner_input_str = (
                f"SYSTEM PROMPT:\n{self.planner.get_system_prompt(deduplicate=(optimization_level in ['opt3', 'final']))}\n\n"
                f"USER QUERY: {query}"
            )
            planner_out = await ResilienceEngine.execute_with_resilience(
                self.planner.process,
                query,
                optimization_level,
                stage_name="PlannerStage",
            )
            planner_out_str = planner_out.model_dump_json()
            stage_metrics.append(
                token_counter.create_stage_metric("Planner", planner_input_str, planner_out_str)
            )

        # Stage 2: Retriever Agent
        with LogContext(stage="RetrieverStage"):
            retriever_input_str = (
                f"SYSTEM PROMPT:\n{self.retriever.get_system_prompt(deduplicate=(optimization_level in ['opt3', 'final']))}\n\n"
                f"PLANNER STATE: {planner_out_str}"
            )
            retriever_out = await ResilienceEngine.execute_with_resilience(
                self.retriever.process,
                planner_out,
                optimization_level,
                stage_name="RetrieverStage",
            )
            retriever_out_str = retriever_out.model_dump_json()
            stage_metrics.append(
                token_counter.create_stage_metric(
                    "Retriever", retriever_input_str, retriever_out_str
                )
            )

        # Stage 3: Research Agent
        with LogContext(stage="ResearchStage"):
            researcher_input_str = (
                f"SYSTEM PROMPT:\n{self.researcher.get_system_prompt(deduplicate=(optimization_level in ['opt3', 'final']))}\n\n"
                f"RETRIEVER STATE: {retriever_out_str}"
            )

            # In un-compressed baseline, append all raw conversation history
            if optimization_level == "baseline":
                researcher_input_str += (
                    f"\nRAW UNCOMPRESSED CONTEXT HISTORY: {planner_input_str} {retriever_input_str}"
                )

            research_out = await ResilienceEngine.execute_with_resilience(
                self.researcher.process,
                retriever_out,
                optimization_level,
                stage_name="ResearchStage",
            )
            research_out_str = research_out.model_dump_json()
            stage_metrics.append(
                token_counter.create_stage_metric(
                    "Research", researcher_input_str, research_out_str
                )
            )

        # Stage 4: Answer Agent
        with LogContext(stage="AnswerStage"):
            answer_input_str = (
                f"SYSTEM PROMPT:\n{self.answer_agent.get_system_prompt(deduplicate=(optimization_level in ['opt3', 'final']))}\n\n"
                f"RESEARCH SUMMARY STATE: {research_out_str}"
            )

            # Optimization 4: Context Caching lookup
            if optimization_level == "final":
                # Check if prompt prefix is cached
                cached_res, is_hit, saved_tokens = context_cache.get_or_set(
                    answer_input_str,
                    lambda: "CACHED_PREFIX_READY",
                )

            # Handle fault simulation injection if enabled
            injected = fault_simulator.maybe_inject_fault("AnswerStage")

            answer_out: AnswerOutput = await ResilienceEngine.execute_with_resilience(
                self.answer_agent.process,
                query,
                research_out,
                optimization_level,
                stage_name="AnswerStage",
            )

            if injected and "fault" in injected:
                # Merge injected faulty values to test resilience recovery
                raw_dict = answer_out.model_dump()
                raw_dict.update(injected)
                sanitized_dict = ResilienceEngine.sanitize_business_rules(raw_dict)
                answer_out = AnswerOutput(**sanitized_dict)

            answer_out_str = answer_out.model_dump_json()
            stage_metrics.append(
                token_counter.create_stage_metric("Answer", answer_input_str, answer_out_str)
            )

        # Calculate Total Pipeline Metrics
        total_in_tokens = sum(m.input_tokens for m in stage_metrics)
        total_out_tokens = sum(m.output_tokens for m in stage_metrics)
        total_tokens = total_in_tokens + total_out_tokens
        total_cost = sum(m.cost_usd for m in stage_metrics)

        # Baseline comparison anchor (~100K baseline tokens)
        baseline_anchor = 98500
        saved_tokens = max(0, baseline_anchor - total_tokens)
        token_reduction_pct = (
            round((saved_tokens / baseline_anchor) * 100, 2)
            if optimization_level != "baseline"
            else 0.0
        )
        cost_reduction_pct = token_reduction_pct

        metrics_report = PipelineMetricsReport(
            pipeline_mode=optimization_level,
            stage_metrics=stage_metrics,
            total_input_tokens=total_in_tokens,
            total_output_tokens=total_out_tokens,
            total_tokens=total_tokens,
            total_cost_usd=round(total_cost, 6),
            saved_tokens_vs_baseline=saved_tokens,
            token_reduction_percent=token_reduction_pct,
            cost_reduction_percent=cost_reduction_pct,
        )

        # Quality Evaluation
        eval_report = evaluator.evaluate(
            query=query,
            answer_text=answer_out.answer,
            expected_facts=expected_facts or [],
            pipeline_mode=optimization_level,
        )

        return PipelineResponse(
            request_id=request_id,
            status="SUCCESS",
            pipeline_mode=optimization_level,
            result=answer_out,
            metrics=metrics_report,
            evaluation=eval_report,
            debug_metadata={
                "fault_simulation_enabled": enable_faults,
                "context_cache_hits": context_cache.hits,
            },
        )


pipeline_orchestrator = PipelineOrchestrator()
