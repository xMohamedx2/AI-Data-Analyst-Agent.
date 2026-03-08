"""
AI Agent Orchestrator — OpenAI function-calling loop.

Implements a ReAct-style agent loop:
  while not done:
    1. Call LLM with available tools
    2. If tool_calls → dispatch to tool functions → append results
    3. If no tool_calls → final response → return
"""

import json
import os
from typing import Any

from openai import OpenAI

from agents.tools.analyze_tool import ANALYZE_TOOL_SPEC, analyze_data
from agents.tools.chart_tool import CHART_TOOL_SPEC, generate_chart
from agents.tools.explain_tool import EXPLAIN_TOOL_SPEC, explain_insights
from agents.tools.inspect_tool import INSPECT_TOOL_SPEC, inspect_dataset
from data_engine.loader import get_schema_info
from prompts.system_prompt import SYSTEM_PROMPT

_client: OpenAI | None = None
MAX_ITERATIONS = 8  # Guard against infinite loops
ALL_TOOLS = [INSPECT_TOOL_SPEC, ANALYZE_TOOL_SPEC, CHART_TOOL_SPEC, EXPLAIN_TOOL_SPEC]


def _get_client() -> OpenAI:
    global _client
    if _client is None:
        _client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    return _client


def _dispatch_tool(name: str, arguments: dict) -> Any:
    """Route a tool call to the appropriate Python function."""
    if name == "inspect_dataset":
        return inspect_dataset(**arguments)
    elif name == "analyze_data":
        return analyze_data(**arguments)
    elif name == "generate_chart":
        return generate_chart(**arguments)
    elif name == "explain_insights":
        return explain_insights(**arguments)
    else:
        return {"error": f"Unknown tool: {name}"}


async def run_agent(
    file_id: str,
    user_message: str,
    history: list[dict],
) -> dict[str, Any]:
    """Run the analysis agent loop.

    Args:
        file_id:      Dataset identifier.
        user_message: Latest user question.
        history:      Previous conversation turns [{role, content}].

    Returns:
        dict with:
            - text (str): Final answer from the agent
            - code (str | None): Last executed code snippet
            - chart_json (str | None): Plotly JSON for rendering
            - execution_result (Any): Raw analysis result
            - tool_trace (list[dict]): Debug trace of all tool calls
    """
    client = _get_client()
    model = os.getenv("OPENAI_MODEL", "gpt-4o")

    # Build conversation messages
    messages: list[dict] = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend(history[-10:])  # Keep last 10 turns for context
    messages.append({"role": "user", "content": user_message})

    # State accumulator
    chart_json: str | None = None
    last_code: str | None = None
    execution_result: Any = None
    tool_trace: list[dict] = []

    for iteration in range(MAX_ITERATIONS):
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            tools=ALL_TOOLS,
            tool_choice="auto",
            temperature=0.1,
        )

        message = response.choices[0].message
        messages.append(message.model_dump())

        # No tool calls → final answer
        if not message.tool_calls:
            return {
                "text": message.content or "",
                "code": last_code,
                "chart_json": chart_json,
                "execution_result": execution_result,
                "tool_trace": tool_trace,
            }

        # Dispatch all tool calls
        for tool_call in message.tool_calls:
            fn_name = tool_call.function.name
            try:
                fn_args = json.loads(tool_call.function.arguments)
            except json.JSONDecodeError:
                fn_args = {}

            tool_result = _dispatch_tool(fn_name, fn_args)
            tool_trace.append({"tool": fn_name, "args": fn_args, "result": tool_result})

            # Capture interesting outputs
            if fn_name == "generate_chart" and tool_result.get("success"):
                chart_json = tool_result["chart_json"]
            elif fn_name == "analyze_data" and tool_result.get("success"):
                execution_result = tool_result.get("result")
                last_code = fn_args.get("code") or fn_args.get("sql")

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(tool_result, default=str),
                }
            )

    # Fallback if max iterations reached
    return {
        "text": "I reached the maximum reasoning steps. Please try rephrasing your question.",
        "code": last_code,
        "chart_json": chart_json,
        "execution_result": execution_result,
        "tool_trace": tool_trace,
    }
