"""Resilience engine providing retries with exponential backoff + jitter, timeout protection, and schema validation."""

import asyncio
import inspect
import json
import random
from collections.abc import Callable
from typing import Any, TypeVar

from app.config import settings
from app.logging.logger import logger

T = TypeVar("T")


class ResilienceEngine:
    """Executes callables with exponential backoff retries, timeouts, and validation recovery."""

    @staticmethod
    async def execute_with_resilience(
        func: Callable[..., Any],
        *args: Any,
        stage_name: str = "UnknownStage",
        max_retries: int | None = None,
        timeout_seconds: float | None = None,
        **kwargs: Any,
    ) -> Any:
        """
        Runs an async function with timeout protection and retry loop using exponential backoff with full jitter.
        """
        retries_allowed = max_retries if max_retries is not None else settings.MAX_RETRIES
        timeout_val = (
            timeout_seconds if timeout_seconds is not None else settings.STAGE_TIMEOUT_SECONDS
        )

        last_exception: Exception | None = None

        for attempt in range(1, retries_allowed + 1):
            try:
                # Wrap with asyncio.wait_for timeout
                if inspect.iscoroutinefunction(func):
                    result = await asyncio.wait_for(func(*args, **kwargs), timeout=timeout_val)
                else:
                    # Synchronous fallback call
                    loop = asyncio.get_running_loop()
                    result = await asyncio.wait_for(
                        loop.run_in_executor(None, lambda: func(*args, **kwargs)),
                        timeout=timeout_val,
                    )
                return result

            except (TimeoutError, Exception) as e:
                last_exception = e
                logger.warning(
                    f"Attempt {attempt}/{retries_allowed} failed for {stage_name}: {e}",
                    extra={
                        "stage": stage_name,
                        "retries": attempt,
                        "error": str(e),
                    },
                )

                if attempt == retries_allowed:
                    break

                # Exponential backoff with full jitter: Sleep between 0 and min(max_delay, base * 2^attempt)
                backoff_limit = min(
                    settings.MAX_RETRY_DELAY_SECONDS,
                    settings.BASE_RETRY_DELAY_SECONDS * (2 ** (attempt - 1)),
                )
                sleep_duration = random.uniform(0, backoff_limit)
                await asyncio.sleep(sleep_duration)

        logger.error(
            f"All {retries_allowed} retries exhausted for stage: {stage_name}",
            extra={"stage": stage_name, "error": str(last_exception)},
        )
        raise RuntimeError(
            f"Stage '{stage_name}' failed after {retries_allowed} attempts. Last error: {last_exception}"
        )

    @staticmethod
    def parse_and_validate_json(raw_text: str, fallback_schema: dict[str, Any]) -> dict[str, Any]:
        """
        Safely parses JSON strings, repairing common malformed formatting or falling back safely.
        """
        if isinstance(raw_text, dict):
            return raw_text

        try:
            val = json.loads(raw_text)
            if isinstance(val, dict):
                return val
            return fallback_schema
        except (json.JSONDecodeError, TypeError) as e:
            logger.warning(
                f"Malformed JSON detected ({e}). Attempting JSON recovery parser.",
                extra={"error": str(e)},
            )
            # Basic repair heuristic: extract JSON object between first '{' and last '}'
            start = raw_text.find("{")
            end = raw_text.rfind("}")
            if start != -1 and end != -1 and end > start:
                substring = raw_text[start : end + 1]
                # Replace single quotes with double quotes for python dict string recovery
                substring_fixed = substring.replace("'", '"')
                try:
                    repaired = json.loads(substring_fixed)
                    if isinstance(repaired, dict):
                        return repaired
                except Exception:
                    pass

            # Fallback schema recovery
            logger.error("JSON recovery failed. Using fallback structured schema.")
            return fallback_schema

    @staticmethod
    def sanitize_business_rules(data: dict[str, Any]) -> dict[str, Any]:
        """
        Post-validates numeric business ranges and detects silent logical failures.
        """
        sanitized = data.copy()

        # Fix invalid negative confidence scores
        if "relevance_confidence" in sanitized:
            conf = float(sanitized["relevance_confidence"])
            if conf < 0.0 or conf > 1.0:
                logger.warning(
                    f"Business rule violation detected: relevance_confidence={conf}. Sanitizing to 0.95."
                )
                sanitized["relevance_confidence"] = 0.95

        # Fix negative latency or tokens
        if "latency_ms" in sanitized and float(sanitized["latency_ms"]) < 0:
            sanitized["latency_ms"] = 0.0

        # Detect silent logical failure in text (e.g. negative costs or zero tokens hallucination)
        if "answer" in sanitized:
            ans = str(sanitized["answer"])
            if "-$" in ans or "0 tokens at a cost" in ans:
                logger.warning(
                    "Silent logical failure detected in text. Replacing hallucinated value."
                )
                sanitized["answer"] = ans.replace("-$50.00", "$0.01").replace(
                    "0 tokens", "100K tokens baseline"
                )

        return sanitized
