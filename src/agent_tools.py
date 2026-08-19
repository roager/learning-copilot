"""Responses API function-tool definition wrapping analyze_training_data."""

from src.tools import analyze_training_data as _analyze_training_data

TOOL_NAME = "analyze_training_data"

TOOLS = [
    {
        "type": "function",
        "name": TOOL_NAME,
        "description": (
            "Return deterministic training-compliance metrics for a single course: "
            "how many employees are assigned, how many completed, how many are "
            "pending, the completion rate as a percentage, and the department "
            "with the most pending assignments for that course."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "course_name": {
                    "type": "string",
                    "description": (
                        "Exact or case-insensitive course name, e.g. "
                        "'Information Security'."
                    ),
                }
            },
            "required": ["course_name"],
            "additionalProperties": False,
        },
    }
]


def call_tool(name: str, course_name: str) -> dict:
    """Dispatch a tool call by name and return the JSON-serializable result.

    Raises ValueError both for an unrecognized tool name and for an unknown
    course (the latter propagated from analyze_training_data), so the caller
    can uniformly convert either into a function_call_output error.
    """
    if name != TOOL_NAME:
        raise ValueError(f"Unexpected tool name requested by agent: '{name}'")
    return _analyze_training_data(course_name)
