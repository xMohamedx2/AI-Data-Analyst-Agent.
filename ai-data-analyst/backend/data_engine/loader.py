"""Data Engine — CSV/Excel Loader with in-memory caching."""

import os
import uuid
from pathlib import Path
from typing import Any

import pandas as pd

# Simple in-memory registry: file_id -> DataFrame
_dataframe_cache: dict[str, pd.DataFrame] = {}
_metadata_cache: dict[str, dict[str, Any]] = {}

UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", "./data/uploads"))


def save_upload(file_bytes: bytes, filename: str) -> str:
    """Persist uploaded bytes and register a new file_id.

    Returns:
        file_id (str): UUID identifying this dataset for subsequent requests.
    """
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    file_id = uuid.uuid4().hex
    ext = Path(filename).suffix.lower()
    dest = UPLOAD_DIR / f"{file_id}{ext}"
    dest.write_bytes(file_bytes)
    return file_id


def load_dataframe(file_id: str) -> pd.DataFrame:
    """Load (and cache) a DataFrame for the given file_id."""
    if file_id in _dataframe_cache:
        return _dataframe_cache[file_id]

    # Find the file on disk
    matches = list(UPLOAD_DIR.glob(f"{file_id}.*"))
    if not matches:
        raise FileNotFoundError(f"No file found for file_id={file_id}")

    path = matches[0]
    ext = path.suffix.lower()

    if ext == ".csv":
        df = pd.read_csv(path)
    elif ext in (".xlsx", ".xls"):
        df = pd.read_excel(path)
    else:
        raise ValueError(f"Unsupported file extension: {ext}")

    _dataframe_cache[file_id] = df
    return df


def get_schema_info(file_id: str) -> dict[str, Any]:
    """Return rich schema metadata for a dataset.

    Includes column names/dtypes, null counts, unique counts, and 5 sample rows.
    """
    if file_id in _metadata_cache:
        return _metadata_cache[file_id]

    df = load_dataframe(file_id)

    columns = []
    for col in df.columns:
        col_info = {
            "name": col,
            "dtype": str(df[col].dtype),
            "null_count": int(df[col].isna().sum()),
            "unique_count": int(df[col].nunique()),
        }
        # Add numeric stats
        if pd.api.types.is_numeric_dtype(df[col]):
            col_info.update(
                {
                    "min": _safe_float(df[col].min()),
                    "max": _safe_float(df[col].max()),
                    "mean": _safe_float(df[col].mean()),
                }
            )
        columns.append(col_info)

    schema = {
        "file_id": file_id,
        "row_count": len(df),
        "column_count": len(df.columns),
        "columns": columns,
        "sample_rows": df.head(5).to_dict(orient="records"),
    }
    _metadata_cache[file_id] = schema
    return schema


def _safe_float(value) -> float | None:
    try:
        return float(value)
    except Exception:
        return None
