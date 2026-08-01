"""Base Agent class defining interface and shared agent instructions."""

from abc import ABC, abstractmethod
from typing import Any

# Shared boilerplate instructions used to demonstrate Prompt Deduplication (Optimization 3)
SHARED_SYSTEM_BOILERPLATE = """
You are a high-performance AI system agent in a multi-agent production environment.
Adhere strictly to structured JSON input and output schemas.
Do not include conversational preamble, pleasantries, or markdown wrapping outside JSON.
Ensure high factual accuracy, explicit citation of source data, and zero hallucinations.
Verify all quantitative figures, system constraints, and logical invariants before returning.
"""


class BaseAgent(ABC):
    """Abstract base agent following SOLID Dependency Inversion Principle."""

    def __init__(self, name: str, model: str = "gpt-4o") -> None:
        self.name = name
        self.model = model

    @abstractmethod
    async def process(self, *args: Any, **kwargs: Any) -> Any:
        """Process agent task and return structured output."""
        pass

    def get_system_prompt(self, deduplicate: bool = False) -> str:
        """
        Returns system prompt. If deduplicate=True (Optimization 3), shared boilerplate is omitted.
        """
        specific_prompt = self.get_agent_specific_prompt()
        if deduplicate:
            return specific_prompt.strip()
        return f"{SHARED_SYSTEM_BOILERPLATE.strip()}\n\n{specific_prompt.strip()}"

    @abstractmethod
    def get_agent_specific_prompt(self) -> str:
        """Returns the specific instruction prompt for this agent."""
        pass
