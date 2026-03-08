"""Safe sandbox code executor for AI-generated Python analysis code."""

import io
import traceback
from contextlib import redirect_stdout
from typing import Any

import pandas as pd
from RestrictedPython import compile_restricted, safe_globals


def _build_safe_globals(df: pd.DataFrame) -> dict[str, Any]:
    """Build a restricted execution namespace with pandas/numpy available."""
    import numpy as np

    globs = dict(safe_globals)
    globs.update(
        {
            "__builtins__": {
                # Safe builtins
                "print": print,
                "len": len,
                "range": range,
                "enumerate": enumerate,
                "zip": zip,
                "list": list,
                "dict": dict,
                "set": set,
                "tuple": tuple,
                "str": str,
                "int": int,
                "float": float,
                "bool": bool,
                "sum": sum,
                "min": min,
                "max": max,
                "abs": abs,
                "round": round,
                "sorted": sorted,
                "reversed": reversed,
                "isinstance": isinstance,
                "type": type,
                "hasattr": hasattr,
                "getattr": getattr,
                "repr": repr,
                "ValueError": ValueError,
                "TypeError": TypeError,
                "KeyError": KeyError,
                "IndexError": IndexError,
            },
            # Pre-injected data context
            "df": df,
            "pd": pd,
            "np": np,
        }
    )
    return globs


def execute_code(code: str, df: pd.DataFrame) -> dict[str, Any]:
    """Execute AI-generated pandas code in a restricted sandbox.

    Args:
        code: Python source code string (may reference `df` and `pd`).
        df: The dataset DataFrame injected into the sandbox namespace.

    Returns:
        dict with keys:
            - success (bool)
            - stdout (str) — captured print output
            - result (Any) — value of `result` variable if assigned
            - result_type (str) — "dataframe", "scalar", "dict", or "none"
            - error (str | None)
    """
    stdout_buf = io.StringIO()
    globs = _build_safe_globals(df)

    try:
        byte_code = compile_restricted(code, "<ai_generated>", "exec")
        with redirect_stdout(stdout_buf):
            exec(byte_code, globs)  # noqa: S102

        raw_result = globs.get("result")
        result_serialized, result_type = _serialize_result(raw_result)

        return {
            "success": True,
            "stdout": stdout_buf.getvalue(),
            "result": result_serialized,
            "result_type": result_type,
            "error": None,
        }

    except SyntaxError as exc:
        return _error_response(f"SyntaxError: {exc}", stdout_buf.getvalue())
    except Exception:  # noqa: BLE001
        return _error_response(traceback.format_exc(), stdout_buf.getvalue())


def _serialize_result(raw) -> tuple[Any, str]:
    """Convert result to JSON-serializable form and identify its type."""
    if raw is None:
        return None, "none"
    if isinstance(raw, pd.DataFrame):
        return raw.to_dict(orient="records"), "dataframe"
    if isinstance(raw, pd.Series):
        return raw.to_dict(), "series"
    if isinstance(raw, dict):
        return raw, "dict"
    if isinstance(raw, (list, tuple)):
        return list(raw), "list"
    # Scalars
    try:
        float(raw)
        return raw, "scalar"
    except (TypeError, ValueError):
        return str(raw), "string"


def _error_response(error_msg: str, stdout: str) -> dict[str, Any]:
    return {
        "success": False,
        "stdout": stdout,
        "result": None,
        "result_type": "none",
        "error": error_msg,
    }
