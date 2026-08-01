"""Structured JSON Logging with context propagation for request correlation."""

import contextvars
import json
import logging
import sys
import time
from typing import Any

# ContextVar for request correlation across async calls
request_id_var: contextvars.ContextVar[str] = contextvars.ContextVar(
    "request_id", default="system-init"
)


class JSONFormatter(logging.Formatter):
    """Custom Formatter outputting structured JSON logs."""

    def format(self, record: logging.LogRecord) -> str:
        log_object: dict[str, Any] = {
            "timestamp": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "message": record.getMessage(),
            "logger": record.name,
            "request_id": request_id_var.get(),
        }

        # Inject extra context fields if present
        for key in [
            "stage",
            "duration_ms",
            "model",
            "retries",
            "error",
            "tokens",
            "cost_usd",
        ]:
            if hasattr(record, key):
                log_object[key] = getattr(record, key)

        if record.exc_info:
            log_object["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_object)


def setup_logger(name: str = "ai_pipeline", level: str = "INFO") -> logging.Logger:
    """Configures and returns a structured JSON logger."""
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))

    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JSONFormatter())
        logger.addHandler(handler)

    return logger


logger = setup_logger()


class LogContext:
    """Context manager to measure duration and log structured events."""

    def __init__(
        self,
        stage: str,
        model: str = "gpt-4o",
        extra_fields: dict[str, Any] | None = None,
    ) -> None:
        self.stage = stage
        self.model = model
        self.extra_fields = extra_fields or {}
        self.start_time: float = 0.0

    def __enter__(self) -> "LogContext":
        self.start_time = time.perf_counter()
        logger.info(
            f"Starting stage: {self.stage}",
            extra={
                "stage": self.stage,
                "model": self.model,
                "duration_ms": 0.0,
                **self.extra_fields,
            },
        )
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        duration_ms = round((time.perf_counter() - self.start_time) * 1000, 2)
        if exc_type:
            logger.error(
                f"Failed stage: {self.stage} - {exc_val}",
                extra={
                    "stage": self.stage,
                    "model": self.model,
                    "duration_ms": duration_ms,
                    "error": str(exc_val),
                    **self.extra_fields,
                },
            )
        else:
            logger.info(
                f"Completed stage: {self.stage}",
                extra={
                    "stage": self.stage,
                    "model": self.model,
                    "duration_ms": duration_ms,
                    **self.extra_fields,
                },
            )
