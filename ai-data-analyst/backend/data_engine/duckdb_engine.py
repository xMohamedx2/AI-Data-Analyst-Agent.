"""DuckDB engine — run SQL queries against in-memory pandas DataFrames."""

from typing import Any

import duckdb
import pandas as pd


def execute_sql(sql: str, df: pd.DataFrame) -> dict[str, Any]:
    """Execute a SQL query on a pandas DataFrame via DuckDB.

    The DataFrame is automatically registered as the virtual table `df`.

    Args:
        sql: SQL query string referencing `df` as the table name.
        df: Source DataFrame.

    Returns:
        dict with keys:
            - success (bool)
            - result (list[dict]) — rows as dicts, or None on error
            - columns (list[str]) — column names
            - row_count (int)
            - error (str | None)
    """
    try:
        con = duckdb.connect(database=":memory:")
        con.register("df", df)
        result_df = con.execute(sql).df()
        con.close()

        return {
            "success": True,
            "result": result_df.to_dict(orient="records"),
            "columns": list(result_df.columns),
            "row_count": len(result_df),
            "error": None,
        }
    except duckdb.Error as exc:
        return {
            "success": False,
            "result": None,
            "columns": [],
            "row_count": 0,
            "error": str(exc),
        }
