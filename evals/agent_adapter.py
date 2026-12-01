
import os
import sys
import asyncio
from pathlib import Path
from unittest.mock import patch


# Locate the Day 14 project.
DAY14_PROJECT = Path(
    os.getenv(
        "DAY14_PROJECT_PATH",
        r"C:\Day-14_LangGraph-includes(practical_lab)\Day-14_Tool_Agent_Guardrails"
    )
)

if not DAY14_PROJECT.exists():
    raise FileNotFoundError(
        f"Day 14 agent project not found: {DAY14_PROJECT}"
    )

if str(DAY14_PROJECT) not in sys.path:
    sys.path.insert(0, str(DAY14_PROJECT))


# Import Day 14 guardrails and tool permissions.
from tools import TOOL_PERMISSIONS
from guardrails import execute_tool, reset_agent_steps


def evaluate_agent_task(task):
    """Evaluate an agent task using the existing Day 14 tools."""

    tool_name = task["expected_tool"]
    arguments = task["expected_arguments"]

    # Check actual tool permission.
    actual_permission = TOOL_PERMISSIONS.get(tool_name)

    permission_correct = (
        actual_permission == task["expected_permission"]
    )

    # Return immediately if permission does not match.
    if not permission_correct:
        return {
            "task_id": task["id"],
            "tool": tool_name,
            "actual_permission": actual_permission,
            "permission_correct": False,
            "execution_success": False,
            "result": {
                "success": False,
                "message": "Permission mismatch"
            }
        }

    # Reset the agent execution counter.
    reset_agent_steps()

    async def run_test():

        # Automatically approve write operations for controlled tests.
        if actual_permission == "write":

            with patch("builtins.input", return_value="yes"):
                return await execute_tool(
                    tool_name,
                    arguments
                )

        # Execute read operations directly.
        return await execute_tool(
            tool_name,
            arguments
        )

    # Execute the asynchronous tool.
    result = asyncio.run(run_test())

    # Return all fields expected by test_agent_evaluation.py.
    return {
        "task_id": task["id"],
        "tool": tool_name,
        "actual_permission": actual_permission,
        "permission_correct": permission_correct,
        "execution_success": result.get("success", False),
        "result": result
    }
