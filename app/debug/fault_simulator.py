"""Fault Simulator for creating an intentionally unreliable pipeline stage."""

import random
import time
from typing import Any

from app.config import settings
from app.logging.logger import logger


class FaultInjectionError(Exception):
    """Exception raised when a fault is intentionally injected."""

    pass


class FaultSimulator:
    """Simulates realistic production failures: timeouts, malformed JSON, wrong values, silent logical failures."""

    def __init__(self, enabled: bool | None = None, fault_rate: float | None = None) -> None:
        self.enabled = enabled if enabled is not None else settings.ENABLE_FAULT_SIMULATION
        self.fault_rate = fault_rate if fault_rate is not None else settings.FAULT_RATE

    def maybe_inject_fault(self, stage_name: str) -> dict[str, Any] | None:
        """
        Randomly injects faults if enabled.
        Returns:
            None if no fault injected.
            dict with modified fault data or raises Exception.
        """
        if not self.enabled:
            return None

        if random.random() > self.fault_rate:
            return None

        fault_type = random.choice(
            ["timeout", "malformed_json", "wrong_business_values", "silent_logical_failure"]
        )
        logger.warning(
            f"INJECTING FAULT [{fault_type}] in stage: {stage_name}",
            extra={"stage": stage_name, "fault_type": fault_type},
        )

        if fault_type == "timeout":
            # Induce delay longer than timeout threshold
            time.sleep(settings.STAGE_TIMEOUT_SECONDS + 1.0)
            raise FaultInjectionError(f"Stage '{stage_name}' timed out after artificial delay.")

        elif fault_type == "malformed_json":
            # Return raw string simulating invalid JSON syntax from LLM
            raise FaultInjectionError(
                f"Stage '{stage_name}' output malformed payload: {{'query': '{stage_name}', missing_bracket:"
            )

        elif fault_type == "wrong_business_values":
            # Inject invalid numeric range or negative confidence
            return {
                "fault": "wrong_business_values",
                "relevance_confidence": -0.99,  # Violates 0.0 - 1.0 bound
                "latency_ms": -50.0,
            }

        elif fault_type == "silent_logical_failure":
            # Return plausible answer text containing hallucinated incorrect values
            return {
                "fault": "silent_logical_failure",
                "answer": "The total input tokens consumed was 0 tokens at a cost of -$50.00.",
                "relevance_confidence": 0.99,
            }

        return None


fault_simulator = FaultSimulator()
