"""API route: Auto-generate an executive dashboard for an uploaded dataset."""

import json
import os

import pandas as pd
import plotly.express as px
from fastapi import APIRouter, HTTPException
from openai import OpenAI

from agents.tools.chart_tool import generate_chart
from data_engine.loader import get_schema_info, load_dataframe
from prompts.system_prompt import DASHBOARD_SYSTEM_PROMPT

router = APIRouter(tags=["dashboard"])

_client: OpenAI | None = None


def _get_client() -> OpenAI:
    global _client
    if _client is None:
        _client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    return _client


@router.get("/dashboard/{file_id}")
async def get_dashboard(file_id: str):
    """Auto-generate an executive dashboard for the given dataset.

    Returns descriptive statistics, key metric cards, and chart JSONs.
    """
    try:
        schema = get_schema_info(file_id)
        df = load_dataframe(file_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"Dataset not found: {file_id}")
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    # --- Key metric cards ---
    numeric_cols = [c for c in schema["columns"] if "float" in c["dtype"] or "int" in c["dtype"]]
    metric_cards = []
    for col_info in numeric_cols[:6]:  # cap at 6
        col = col_info["name"]
        metric_cards.append(
            {
                "label": col.replace("_", " ").title(),
                "value": round(float(df[col].mean()), 2),
                "min": col_info.get("min"),
                "max": col_info.get("max"),
                "type": "average",
            }
        )

    # --- Auto-generate charts ---
    charts = []

    # Chart 1: Distribution of first numeric column
    if numeric_cols:
        col = numeric_cols[0]["name"]
        chart = generate_chart(
            data=df[[col]].dropna().to_dict(orient="records"),
            chart_type="histogram",
            x_column=col,
            y_column=col,
            title=f"Distribution of {col.replace('_', ' ').title()}",
        )
        if chart["success"]:
            charts.append({"title": chart["chart_json"], "chart_json": chart["chart_json"]})

    # Chart 2: Bar chart of second numeric vs first categorical
    categorical_cols = [
        c["name"]
        for c in schema["columns"]
        if "object" in c["dtype"] and c["unique_count"] <= 20
    ]
    if categorical_cols and len(numeric_cols) >= 1:
        cat_col = categorical_cols[0]
        num_col = numeric_cols[0]["name"]
        agg_df = df.groupby(cat_col)[num_col].mean().reset_index()
        agg_df.columns = [cat_col, num_col]
        chart2 = generate_chart(
            data=agg_df.to_dict(orient="records"),
            chart_type="bar",
            x_column=cat_col,
            y_column=num_col,
            title=f"Average {num_col.replace('_',' ').title()} by {cat_col.replace('_',' ').title()}",
        )
        if chart2["success"]:
            charts.append({"title": chart2["chart_json"], "chart_json": chart2["chart_json"]})

    # Chart 3: Time-series if date-like column exists
    date_cols = [
        c["name"]
        for c in schema["columns"]
        if any(kw in c["name"].lower() for kw in ("date", "time", "week", "month", "year", "day"))
    ]
    if date_cols and numeric_cols:
        date_col = date_cols[0]
        num_col = numeric_cols[0]["name"]
        try:
            ts_df = df[[date_col, num_col]].copy()
            ts_df[date_col] = pd.to_datetime(ts_df[date_col], errors="coerce")
            ts_df = ts_df.dropna().sort_values(date_col)
            chart3 = generate_chart(
                data=ts_df.to_dict(orient="records"),
                chart_type="line",
                x_column=date_col,
                y_column=num_col,
                title=f"{num_col.replace('_',' ').title()} Over Time",
            )
            if chart3["success"]:
                charts.append({"title": chart3["chart_json"], "chart_json": chart3["chart_json"]})
        except Exception:
            pass

    # --- LLM summary ---
    client = _get_client()
    model = os.getenv("OPENAI_MODEL", "gpt-4o")
    desc_stats = df.describe(include="all").to_json()[:3000]

    try:
        resp = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": DASHBOARD_SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": (
                        f"Dataset schema: {json.dumps(schema, default=str)[:2000]}\n\n"
                        f"Descriptive stats: {desc_stats}"
                    ),
                },
            ],
            response_format={"type": "json_object"},
            temperature=0.2,
        )
        summary = json.loads(resp.choices[0].message.content)
    except Exception:
        summary = {"overview": "Dataset loaded and ready for analysis.", "highlights": []}

    return {
        "file_id": file_id,
        "schema": schema,
        "metric_cards": metric_cards,
        "charts": charts,
        "summary": summary,
    }
