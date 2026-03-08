"""Agent tool: Generate Plotly chart JSON from analysis results."""

import json
from typing import Any

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd


def generate_chart(
    data: list[dict],
    chart_type: str,
    x_column: str,
    y_column: str,
    title: str = "",
    color_column: str | None = None,
) -> dict[str, Any]:
    """Render a Plotly chart and return its JSON config.

    Args:
        data:         List of row dicts (from analysis result).
        chart_type:   One of: "bar", "line", "scatter", "pie", "histogram", "heatmap", "box".
        x_column:     Column name for the X axis.
        y_column:     Column name for the Y axis (or values for pie).
        title:        Chart title.
        color_column: Optional column used to segment/color traces.

    Returns:
        dict with keys:
            - success (bool)
            - chart_json (str) — Plotly JSON string (fig.to_json())
            - error (str | None)
    """
    try:
        df = pd.DataFrame(data)
        common_kwargs = dict(
            x=x_column,
            y=y_column,
            title=title,
            color=color_column,
            template="plotly_dark",
        )

        if chart_type == "bar":
            fig = px.bar(df, **common_kwargs)
        elif chart_type == "line":
            fig = px.line(df, **common_kwargs, markers=True)
        elif chart_type == "scatter":
            fig = px.scatter(df, **common_kwargs)
        elif chart_type == "pie":
            fig = px.pie(df, names=x_column, values=y_column, title=title)
        elif chart_type == "histogram":
            fig = px.histogram(df, x=x_column, title=title, template="plotly_dark")
        elif chart_type == "box":
            fig = px.box(df, x=x_column, y=y_column, title=title, template="plotly_dark")
        elif chart_type == "heatmap":
            pivot = df.pivot(index=x_column, columns=color_column or y_column, values=y_column)
            fig = go.Figure(data=go.Heatmap(z=pivot.values, x=pivot.columns, y=pivot.index))
            fig.update_layout(title=title, template="plotly_dark")
        else:
            fig = px.bar(df, **common_kwargs)

        # Style: transparent background for embeds
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#e2e8f0"),
        )

        return {"success": True, "chart_json": fig.to_json(), "error": None}

    except Exception as exc:  # noqa: BLE001
        return {"success": False, "chart_json": None, "error": str(exc)}


# OpenAI function-calling tool spec
CHART_TOOL_SPEC = {
    "type": "function",
    "function": {
        "name": "generate_chart",
        "description": (
            "Generate a Plotly chart from tabular analysis results. "
            "Call this after analyze_data to visualize the output. "
            "Choose the most appropriate chart type for the data."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "data": {
                    "type": "array",
                    "items": {"type": "object"},
                    "description": "List of row dicts. Usually the `result` from analyze_data.",
                },
                "chart_type": {
                    "type": "string",
                    "enum": ["bar", "line", "scatter", "pie", "histogram", "box", "heatmap"],
                    "description": "Type of chart to render.",
                },
                "x_column": {
                    "type": "string",
                    "description": "Column name for the X axis.",
                },
                "y_column": {
                    "type": "string",
                    "description": "Column name for the Y axis.",
                },
                "title": {
                    "type": "string",
                    "description": "Chart title.",
                },
                "color_column": {
                    "type": "string",
                    "description": "Optional column for color segmentation.",
                },
            },
            "required": ["data", "chart_type", "x_column", "y_column", "title"],
        },
    },
}
