"""Quality Evaluator for measuring fact recall, answer validity, and accuracy score."""

from app.logging.logger import logger
from app.validation.schemas import EvaluationReport


class QualityEvaluator:
    """Evaluates multi-agent output against ground truth expected facts and business rules."""

    def evaluate(
        self,
        query: str,
        answer_text: str,
        expected_facts: list[str],
        pipeline_mode: str,
    ) -> EvaluationReport:
        """Computes fact recall, checks validity, and generates an evaluation report."""
        if not expected_facts:
            # Default ground truth set if none provided
            expected_facts = [
                "100K input tokens baseline",
                "Context filtering",
                "State compression",
                "Prompt deduplication",
                "Context caching",
            ]

        matched_facts: list[str] = []
        missing_facts: list[str] = []

        answer_lower = answer_text.lower()
        for fact in expected_facts:
            # Flexible keyword/phrase matching
            fact_tokens = [t.lower() for t in fact.split() if len(t) > 2]
            if any(token in answer_lower for token in fact_tokens):
                matched_facts.append(fact)
            else:
                missing_facts.append(fact)

        recall_score = round(len(matched_facts) / len(expected_facts), 4) if expected_facts else 1.0

        # Answer validation check
        validation_passed = len(answer_text.strip()) > 20 and recall_score >= 0.50

        # Weighted final evaluation score (70% recall, 30% validity)
        eval_score = round((0.7 * recall_score) + (0.3 * (1.0 if validation_passed else 0.0)), 4)

        tradeoff_notes = (
            f"Mode '{pipeline_mode}': Achieved {recall_score * 100:.1f}% fact recall. "
            f"Matched {len(matched_facts)}/{len(expected_facts)} key ground truth facts. "
            f"Answer validity status: {'PASSED' if validation_passed else 'FAILED'}."
        )

        logger.info(
            f"Quality Evaluation [{pipeline_mode}]: Recall={recall_score}, Score={eval_score}",
            extra={
                "stage": "QualityEvaluation",
                "recall_score": recall_score,
                "eval_score": eval_score,
                "pipeline_mode": pipeline_mode,
            },
        )

        return EvaluationReport(
            query=query,
            pipeline_mode=pipeline_mode,
            total_expected_facts=len(expected_facts),
            matched_facts=matched_facts,
            missing_facts=missing_facts,
            fact_recall_score=recall_score,
            answer_validation_passed=validation_passed,
            evaluation_score=eval_score,
            tradeoff_notes=tradeoff_notes,
        )


evaluator = QualityEvaluator()
