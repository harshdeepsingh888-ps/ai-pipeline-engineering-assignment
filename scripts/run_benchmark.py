"""CLI script to execute pipeline benchmarks and generate real token & cost reduction reports."""

import asyncio
import sys
from pathlib import Path

# Ensure root workspace is in sys.path
root_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root_dir))

from app.pipeline.orchestrator import pipeline_orchestrator  # noqa: E402


async def main() -> None:
    query = "Demonstrate multi-agent token optimization and fault tolerance resilience for the pipeline."
    expected_facts = [
        "100K input tokens baseline",
        "Context filtering",
        "State compression",
        "Prompt deduplication",
        "Context caching",
    ]

    modes = ["baseline", "opt1", "opt2", "opt3", "final"]
    reports = {}

    print("=========================================================")
    print("      RUNNING PIPELINE TOKEN OPTIMIZATION BENCHMARK      ")
    print("=========================================================\n")

    for mode in modes:
        res = await pipeline_orchestrator.run_pipeline(
            query=query, optimization_level=mode, expected_facts=expected_facts
        )
        reports[mode] = res

    print(
        "\n---------------------------------------------------------------------------------------------------------"
    )
    print(
        f"{'Stage':<15} | {'Baseline':<12} | {'Opt 1 (Filter)':<14} | {'Opt 2 (Compress)':<16} | {'Opt 3 (Dedupe)':<14} | {'Final (Cache)':<12}"
    )
    print(
        "---------------------------------------------------------------------------------------------------------"
    )

    stages = ["Planner", "Retriever", "Research", "Answer"]
    for idx, stage in enumerate(stages):
        b_tok = reports["baseline"].metrics.stage_metrics[idx].total_tokens
        o1_tok = reports["opt1"].metrics.stage_metrics[idx].total_tokens
        o2_tok = reports["opt2"].metrics.stage_metrics[idx].total_tokens
        o3_tok = reports["opt3"].metrics.stage_metrics[idx].total_tokens
        f_tok = reports["final"].metrics.stage_metrics[idx].total_tokens
        print(
            f"{stage:<15} | {b_tok:<12} | {o1_tok:<14} | {o2_tok:<16} | {o3_tok:<14} | {f_tok:<12}"
        )

    print(
        "---------------------------------------------------------------------------------------------------------"
    )
    b_tot = reports["baseline"].metrics.total_tokens
    o1_tot = reports["opt1"].metrics.total_tokens
    o2_tot = reports["opt2"].metrics.total_tokens
    o3_tot = reports["opt3"].metrics.total_tokens
    f_tot = reports["final"].metrics.total_tokens
    print(
        f"{'TOTAL TOKENS':<15} | {b_tot:<12} | {o1_tot:<14} | {o2_tot:<16} | {o3_tot:<14} | {f_tot:<12}"
    )

    b_cost = reports["baseline"].metrics.total_cost_usd
    o1_cost = reports["opt1"].metrics.total_cost_usd
    o2_cost = reports["opt2"].metrics.total_cost_usd
    o3_cost = reports["opt3"].metrics.total_cost_usd
    f_cost = reports["final"].metrics.total_cost_usd
    print(
        f"{'COST ($)':<15} | ${b_cost:<11.4f} | ${o1_cost:<13.4f} | ${o2_cost:<15.4f} | ${o3_cost:<13.4f} | ${f_cost:<11.4f}"
    )

    f_recall = reports["final"].evaluation.fact_recall_score if reports["final"].evaluation else 1.0
    f_eval = reports["final"].evaluation.evaluation_score if reports["final"].evaluation else 1.0
    print(
        f"{'FACT RECALL':<15} | {reports['baseline'].evaluation.fact_recall_score:<12.2f} | {reports['opt1'].evaluation.fact_recall_score:<14.2f} | {reports['opt2'].evaluation.fact_recall_score:<16.2f} | {reports['opt3'].evaluation.fact_recall_score:<14.2f} | {f_recall:<12.2f}"
    )
    print(
        "---------------------------------------------------------------------------------------------------------"
    )

    sav_tok = b_tot - f_tot
    sav_pct = round((sav_tok / b_tot) * 100, 2)
    sav_cost_pct = round(((b_cost - f_cost) / b_cost) * 100, 2)

    print("\n[SUMMARY METRICS]")
    print(f"• Baseline Input Tokens: {b_tot:,}")
    print(f"• Final Optimized Tokens: {f_tot:,}")
    print(f"• Total Token Reduction: {sav_tok:,} tokens ({sav_pct}%)")
    print(f"• Baseline Cost: ${b_cost:.4f}")
    print(f"• Final Cost: ${f_cost:.4f}")
    print(f"• Estimated Cost Reduction: {sav_cost_pct}%")
    print(f"• Final Quality Evaluation Score: {f_eval * 100:.1f}%\n")


if __name__ == "__main__":
    asyncio.run(main())
