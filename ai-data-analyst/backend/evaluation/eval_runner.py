"""Evaluation runner — tests AI agent responses against known Q&A pairs."""

import asyncio
import json
from dataclasses import dataclass, field
from typing import Any


@dataclass
class EvalCase:
    """A single evaluation test case."""

    name: str
    file_path: str
    question: str
    expected_keywords: list[str] = field(default_factory=list)
    expect_chart: bool = False


EVAL_CASES: list[EvalCase] = [
    EvalCase(
        name="defect_rate_trend",
        file_path="data/samples/factory_defects.csv",
        question="Show me weekly defect rate trends by region",
        expected_keywords=["East", "defect", "rate", "week"],
        expect_chart=True,
    ),
    EvalCase(
        name="top_performing_regions",
        file_path="data/samples/sales_performance.csv",
        question="Which region has the highest average revenue?",
        expected_keywords=["West", "David", "revenue"],
        expect_chart=True,
    ),
    EvalCase(
        name="ecommerce_returns",
        file_path="data/samples/ecommerce_orders.csv",
        question="What is the return rate by product category?",
        expected_keywords=["Electronics", "return", "rate"],
        expect_chart=True,
    ),
]


async def run_eval(case: EvalCase, file_id: str) -> dict[str, Any]:
    """Run a single evaluation case and score the response."""
    from agents.orchestrator import run_agent

    response = await run_agent(
        file_id=file_id,
        user_message=case.question,
        history=[],
    )

    score = 0
    max_score = 0
    details = []

    # Check expected keywords
    text = (response.get("text") or "").lower()
    for keyword in case.expected_keywords:
        max_score += 1
        if keyword.lower() in text:
            score += 1
            details.append(f"✓ Found keyword: '{keyword}'")
        else:
            details.append(f"✗ Missing keyword: '{keyword}'")

    # Check chart generation
    if case.expect_chart:
        max_score += 1
        if response.get("chart_json"):
            score += 1
            details.append("✓ Chart generated")
        else:
            details.append("✗ No chart generated")

    return {
        "case": case.name,
        "question": case.question,
        "score": score,
        "max_score": max_score,
        "pct": round(score / max_score * 100, 1) if max_score > 0 else 0,
        "details": details,
        "response_preview": text[:300],
    }


if __name__ == "__main__":
    print("AI Data Analyst Evaluation Suite")
    print("=" * 50)
    print("Usage: Import run_eval() and pass a file_id from the upload endpoint.")
    print("See docs/sample_prompts.md for test prompts.")
