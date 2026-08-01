"""Context Caching mechanism (Optimization 4) to eliminate duplicate prompt tokens."""

import hashlib
from typing import Any

from app.logging.logger import logger
from app.metrics.token_counter import token_counter


class ContextCache:
    """In-memory Context Cache for storing and reusing prompt/context prefixes."""

    def __init__(self) -> None:
        self._cache: dict[str, dict[str, Any]] = {}
        self.hits: int = 0
        self.misses: int = 0
        self.saved_prompt_tokens: int = 0

    def _compute_key(self, context_text: str) -> str:
        """Hash string context into SHA256 cache key."""
        return hashlib.sha256(context_text.encode("utf-8")).hexdigest()

    def get_or_set(self, context_text: str, generator_fn: Any) -> tuple[str, bool, int]:
        """
        Lookup context response in cache or execute generator function.
        Returns: (result_content, is_cache_hit, saved_tokens)
        """
        key = self._compute_key(context_text)
        token_count = token_counter.count_tokens(context_text)

        if key in self._cache:
            self.hits += 1
            self.saved_prompt_tokens += token_count
            logger.info(
                f"Context Cache HIT (Saved {token_count} tokens)",
                extra={"cache_key": key[:8], "saved_tokens": token_count},
            )
            return self._cache[key]["result"], True, token_count

        self.misses += 1
        result = generator_fn()
        self._cache[key] = {"result": result, "token_count": token_count}
        logger.info(
            f"Context Cache MISS (Cached {token_count} tokens)",
            extra={"cache_key": key[:8], "token_count": token_count},
        )
        return result, False, 0

    def clear(self) -> None:
        """Clear cache state."""
        self._cache.clear()
        self.hits = 0
        self.misses = 0
        self.saved_prompt_tokens = 0


context_cache = ContextCache()
