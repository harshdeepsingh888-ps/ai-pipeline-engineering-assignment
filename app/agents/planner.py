"""Planner Agent decomposing user queries into execution plans."""

from app.agents.base import BaseAgent
from app.validation.schemas import PlannerOutput, PlanStep


class PlannerAgent(BaseAgent):
    """Planner Agent decomposes incoming user requests into structured plan steps."""

    def __init__(self, model: str = "gpt-4o") -> None:
        super().__init__(name="Planner", model=model)

    def get_agent_specific_prompt(self) -> str:
        return """
ROLE: Planner Agent
TASK: Analyze user query, identify core domain intent, extract key search terms, and decompose into step-by-step resolution steps.
OUTPUT REQUIREMENT: Structured JSON schema matching PlannerOutput.
"""

    async def process(self, query: str, optimization_level: str = "final") -> PlannerOutput:
        deduplicate = optimization_level in ["opt3", "final"]
        _system_prompt = self.get_system_prompt(deduplicate=deduplicate)

        keywords = [k.lower() for k in query.split() if len(k) > 2]

        steps = [
            PlanStep(
                step_number=1,
                description=f"Retrieve high-relevance knowledge base documents for: '{query}'",
                target_component="RetrieverAgent",
            ),
            PlanStep(
                step_number=2,
                description="Synthesize research findings and extract key numerical facts.",
                target_component="ResearchAgent",
            ),
            PlanStep(
                step_number=3,
                description="Construct final user answer with citations and quality validation.",
                target_component="AnswerAgent",
            ),
        ]

        return PlannerOutput(
            query=query,
            intent="token_optimization_and_resilience_query",
            steps=steps,
            keywords=keywords,
        )
