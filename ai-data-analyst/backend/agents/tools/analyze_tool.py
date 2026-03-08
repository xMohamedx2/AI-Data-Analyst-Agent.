"""Agent tool: Execute AI-generated Python code or SQL against dataset."""

import json
from typing import Any

from data_engine.duckdb_engine import execute_sql
from data_engine.executor import execute_code
from data_engine.loader import load_dataframe


def analyze_data(
    file_id: str,
    code: str | None = None,
    sql: str | None = None,
) -> dict[str, Any]:
    """Execute pandas Python code or a DuckDB SQL query against the dataset.

    Exactly one of `code` or `sql` must be provided. The code may reference
    the variable `df` (the loaded DataFrame) and `pd` (pandas).

    Args:
        file_id: Dataset identifier.
        code: Python code string using pandas (`df`, `pd` are pre-injected).
              Assign the final output to a variable named `result`.
        sql:  DuckDB-compatible SQL query referencing table `df`.

    Returns:
        Execution result dict with success, result, and error fields.
    """
    try:
        df = load_dataframe(file_id)
    except FileNotFoundError:
        return {"success": False, "error": f"Dataset not found: {file_id}"}

    if sql:
        return execute_sql(sql, df)
    elif code:
        return execute_code(code, df)
    else:
        return {"success": False, "error": "Provide either `code` or `sql`."}


# OpenAI function-calling tool spec
ANALYZE_TOOL_SPEC = {
    "type": "function",
    "function": {
        "name": "analyze_data",
        "description": (
            "Execute Python (pandas) code or a SQL query against the uploaded dataset "
            "to answer the user's question. "
            "For Python, reference the DataFrame as `df` and assign final output to `result`. "
            "For SQL, reference the table as `df`. "
            "Use this to compute statistics, filter rows, group by categories, "
            "calculate time-series trends, detect anomalies, etc."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "file_id": {
                    "type": "string",
                    "description": "The file_id of the dataset to query.",
                },
                "code": {
                    "type": "string",
                    "description": (
                        "Python code using pandas. `df` and `pd` are pre-available. "
                        "Assign your final result to a variable named `result`."
                    ),
                },
                "sql": {
                    "type": "string",
                    "description": "DuckDB SQL query. Reference the dataset table as `df`.",
                },
            },
            "required": ["file_id"],
        },
    },
}
