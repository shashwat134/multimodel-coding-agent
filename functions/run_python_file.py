from __future__ import annotations

import os
import subprocess
from typing import Sequence


def _resolve_path(working_directory: str, file_path: str) -> tuple[str, str] | tuple[None, str]:
    base = os.path.abspath(working_directory)
    target = os.path.abspath(os.path.join(base, file_path))
    try:
        if os.path.commonpath([base, target]) != base:
            return None, f"Error: '{file_path}' is not in the working directory."
    except ValueError:
        return None, f"Error: '{file_path}' is not in the working directory."
    return target, ""


def run_python_file(working_directory: str, file_path: str, args: Sequence[str] | None = None) -> str:
    if not file_path.endswith(".py"):
        return f"Error: '{file_path}' is not a Python file."

    absolute_file_path, error = _resolve_path(working_directory, file_path)
    if absolute_file_path is None:
        return error
    if not os.path.exists(absolute_file_path):
        return f"Error: '{file_path}' does not exist."
    if not os.path.isfile(absolute_file_path):
        return f"Error: '{file_path}' is not a file."

    cmd = ["python3", absolute_file_path, *(args or [])]
    try:
        completed = subprocess.run(
            cmd,
            cwd=os.path.abspath(working_directory),
            capture_output=True,
            text=True,
            timeout=30,
        )
    except subprocess.TimeoutExpired:
        return f"Error: running '{file_path}' timed out after 30 seconds."
    except Exception as exc:
        return f"Error: {exc}"

    stdout = completed.stdout.strip()
    stderr = completed.stderr.strip()
    output_parts = []
    if stdout:
        output_parts.append(f"stdout:\n{stdout}")
    if stderr:
        output_parts.append(f"stderr:\n{stderr}")
    if completed.returncode != 0:
        output_parts.append(f"exit code: {completed.returncode}")
    if not output_parts:
        return "no output produced"
    return "\n\n".join(output_parts)


run_python_file_schema = {
    "name": "run_python_file",
    "description": "Run a Python file inside the working directory with optional string arguments.",
    "parameters": {
        "type": "object",
        "properties": {
            "file_path": {
                "type": "string",
                "description": "Relative path to a Python file inside the working directory.",
            },
            "args": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Optional command-line arguments passed to the Python file.",
            },
        },
        "required": ["file_path"],
    },
}
