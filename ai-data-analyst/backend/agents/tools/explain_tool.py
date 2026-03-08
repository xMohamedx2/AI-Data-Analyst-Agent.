"""Agent tool: Generate natural-language explanations via LLM."""

import os
from typing import Any

from openai import OpenAI

_client: OpenAI | None = None


def _get_client() -> OpenAI:
    global _client
    if _client is None:
        _client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    return _client


def explain_insights(
    question: str,
    analysis_result: dict,
    schema_info: dict,
) -> dict[str, Any]:
    """Generate a plain-English explanation of analysis results.

    Args:
        question:        The original user question.
        analysis_result: The result dict from analyze_data.
        schema_info:     Dataset schema metadata.

    Returns:
        dict with keys:
            - success (bool)
            - explanation (str) — conversational explanation
            - key_findings (list[str]) — bullet-point findings
            - recommendations (list[str]) — optional action items
            - error (str | None)
    """
    client = _get_client()
    model = os.getenv("OPENAI_MODEL", "gpt-4o")

    result_summary = str(analysis_result.get("result", ""))[:2000]  # truncate

    prompt = f"""You are a data analyst explaining findings to a business stakeholder.

User question: {question}

Dataset has {schema_info.get('row_count', 'N/A')} rows and columns: {[c['name'] for c in schema_info.get('columns', [])]}

Analysis result:
{result_summary}

Provide:
1. A clear, conversational explanation (2-4 sentences) of what the data shows.
2. 3-5 key findings as bullet points.
3. 1-3 actionable recommendations based on the findings.

Respond in JSON format:
{{
  "explanation": "...",
  "key_findings": ["...", "..."],
  "recommendations": ["...", "..."]
}}"""

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            temperature=0.3,
        )
        import json
        content = json.loads(response.choices[0].message.content)
        return {
            "success": True,
            "explanation": content.get("explanation", ""),
            "key_findings": content.get("key_findings", []),
            "recommendations": content.get("recommendations", []),
            "error": None,
        }
    except Exception as exc:  # noqa: BLE001
        return {
            "success": False,
            "explanation": "",
            "key_findings": [],
            "recommendations": [],
            "error": str(exc),
        }


# OpenAI function-calling tool spec
EXPLAIN_TOOL_SPEC = {
    "type": "function",
    "function": {
        "name": "explain_insights",
        "description": (
            "Generate a natural-language explanation of analysis results for the user. "
            "Call this as the final step to translate findings into plain English, "
            "summarize key takeaways, and provide actionable recommendations."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "question": {
                    "type": "string",
                    "description": "The original user question.",
                },
                "analysis_result": {
                    "type": "object",
                    "description": "The result dict returned by analyze_data.",
                },
                "schema_info": {
                    "type": "object",
                    "description": "Dataset schema metadata returned by inspect_dataset.",
                },
            },
            "required": ["question", "analysis_result", "schema_info"],
        },
    },
}
