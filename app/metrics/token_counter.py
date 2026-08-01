"""Token counter using tiktoken for precise measurement and cost estimation."""

import tiktoken

from app.config import settings
from app.logging.logger import logger
from app.validation.schemas import StageTokenMetric


class TokenCounter:
    """Accurate token counter using tiktoken encodings."""

    def __init__(self, encoding_name: str | None = None) -> None:
        self.encoding_name = encoding_name or settings.TIKTOKEN_ENCODING
        try:
            self.encoding = tiktoken.get_encoding(self.encoding_name)
        except Exception as e:
            logger.warning(
                f"Failed to load tiktoken encoding {self.encoding_name}: {e}. Falling back to cl100k_base."
            )
            self.encoding = tiktoken.get_encoding("cl100k_base")

    def count_tokens(self, text: str) -> int:
        """Count exact tokens in a string."""
        if not text:
            return 0
        return len(self.encoding.encode(text))

    def calculate_cost(
        self,
        input_tokens: int,
        output_tokens: int,
        input_rate_per_1m: float | None = None,
        output_rate_per_1m: float | None = None,
    ) -> float:
        """Calculate USD cost given token counts and rates per 1M tokens."""
        in_rate = (
            input_rate_per_1m
            if input_rate_per_1m is not None
            else settings.INPUT_COST_PER_1M_TOKENS
        )
        out_rate = (
            output_rate_per_1m
            if output_rate_per_1m is not None
            else settings.OUTPUT_COST_PER_1M_TOKENS
        )

        input_cost = (input_tokens / 1_000_000) * in_rate
        output_cost = (output_tokens / 1_000_000) * out_rate
        return round(input_cost + output_cost, 6)

    def create_stage_metric(
        self, stage: str, input_text: str, output_text: str
    ) -> StageTokenMetric:
        """Generates a StageTokenMetric model for a single pipeline stage execution."""
        in_tokens = self.count_tokens(input_text)
        out_tokens = self.count_tokens(output_text)
        total_tokens = in_tokens + out_tokens
        cost = self.calculate_cost(in_tokens, out_tokens)

        return StageTokenMetric(
            stage=stage,
            input_tokens=in_tokens,
            output_tokens=out_tokens,
            total_tokens=total_tokens,
            cost_usd=cost,
        )


token_counter = TokenCounter()
