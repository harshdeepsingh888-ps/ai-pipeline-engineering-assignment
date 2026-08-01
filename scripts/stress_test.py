"""CLI Stress Testing Script simulating concurrent requests with fault injection."""

import argparse
import asyncio
import statistics
import sys
import time
from pathlib import Path

root_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root_dir))

from app.pipeline.orchestrator import pipeline_orchestrator  # noqa: E402


async def worker(
    worker_id: int,
    num_requests: int,
    enable_faults: bool,
    latencies: list[float],
    successes: list[bool],
) -> None:
    """Worker task executing requests concurrently."""
    query = f"Worker {worker_id} stress query for multi-agent reliability."

    for i in range(num_requests):
        start = time.perf_counter()
        try:
            res = await pipeline_orchestrator.run_pipeline(
                query=query, optimization_level="final", enable_faults=enable_faults
            )
            elapsed = (time.perf_counter() - start) * 1000
            latencies.append(elapsed)
            successes.append(res.status == "SUCCESS")
        except Exception as e:
            elapsed = (time.perf_counter() - start) * 1000
            latencies.append(elapsed)
            successes.append(False)
            print(f"[Worker {worker_id}] Request {i + 1} failed: {e}")


async def main() -> None:
    parser = argparse.ArgumentParser(description="Multi-Agent Pipeline Stress Tester")
    parser.add_argument("--concurrency", type=int, default=5, help="Number of concurrent workers")
    parser.add_argument("--requests", type=int, default=20, help="Total requests per worker")
    parser.add_argument("--faults", action="store_true", help="Enable random fault injection")
    args = parser.parse_args()

    print("=========================================================")
    print("        RUNNING PIPELINE STRESS & LATENCY TEST           ")
    print(f"  Concurrency: {args.concurrency} workers | Requests/worker: {args.requests}")
    print(f"  Fault Simulation Enabled: {args.faults}")
    print("=========================================================\n")

    latencies: list[float] = []
    successes: list[bool] = []

    start_total = time.perf_counter()
    tasks = [
        worker(i, args.requests, args.faults, latencies, successes) for i in range(args.concurrency)
    ]
    await asyncio.gather(*tasks)
    total_time = time.perf_counter() - start_total

    total_reqs = len(latencies)
    succ_count = sum(1 for s in successes if s)
    succ_rate = (succ_count / total_reqs * 100) if total_reqs else 0.0

    latencies_sorted = sorted(latencies)
    p50 = statistics.median(latencies_sorted) if latencies_sorted else 0.0
    p95 = latencies_sorted[int(len(latencies_sorted) * 0.95)] if latencies_sorted else 0.0
    p99 = latencies_sorted[int(len(latencies_sorted) * 0.99)] if latencies_sorted else 0.0
    avg_lat = statistics.mean(latencies_sorted) if latencies_sorted else 0.0
    rps = total_reqs / total_time if total_time > 0 else 0.0

    print("---------------------------------------------------------")
    print(f"  Total Requests Processed: {total_reqs}")
    print(f"  Successful Requests:     {succ_count} ({succ_rate:.1f}%)")
    print(f"  Failed Requests:         {total_reqs - succ_count}")
    print(f"  Total Duration:          {total_time:.2f} seconds")
    print(f"  Throughput (RPS):        {rps:.2f} req/sec")
    print("---------------------------------------------------------")
    print("  LATENCY DISTRIBUTION (ms):")
    print(f"    Average: {avg_lat:.2f} ms")
    print(f"    p50:     {p50:.2f} ms")
    print(f"    p95:     {p95:.2f} ms")
    print(f"    p99:     {p99:.2f} ms")
    print("---------------------------------------------------------\n")


if __name__ == "__main__":
    asyncio.run(main())
