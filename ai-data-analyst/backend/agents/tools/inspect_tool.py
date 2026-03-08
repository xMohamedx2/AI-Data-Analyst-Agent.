"""Agent tool: Inspect dataset schema and sample data."""

from typing import Any

from data_engine.loader import get_schema_info


def inspect_dataset(file_id: str) -> dict[str, Any]:
    """Return schema metadata for the dataset identified by file_id.

    Returns column names, dtypes, null counts, numeric stats, and sample rows.
    This is always the first tool the agent calls when analyzing a new dataset.
    """
    try:
        return get_schema_info(file_id)
    except FileNotFoundError:
        return {"error": f"Dataset not found: file_id={file_id}"}


# OpenAI function-calling tool spec
INSPECT_TOOL_SPEC = {
    "type": "function",
    "function": {
        "name": "inspect_dataset",
        "description": (
            "Inspect the uploaded dataset to understand its schema. "
            "Returns column names, data types, null counts, unique value counts, "
            "numeric statistics (min/max/mean), and 5 sample rows. "
            "Always call this first before writing any analysis code."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "file_id": {
                    "type": "string",
                    "description": "The file_id returned when the dataset was uploaded.",
                }
            },
            "required": ["file_id"],
        },
    },
}
