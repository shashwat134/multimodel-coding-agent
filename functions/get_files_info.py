from __future__ import annotations

import os
from typing import Optional


def _resolve_path(working_directory: str, relative_path: Optional[str]) -> tuple[str, str] | tuple[None, str]:
    base = os.path.abspath(working_directory)
    target = os.path.abspath(os.path.join(base, relative_path or "."))
    if not target.startswith(base):
        return None, f"Error: '{relative_path or '.'}' is not in the working directory."
    return target, ""


def get_files_info(working_directory: str, directory: Optional[str] = None) -> str:
    absolute_directory, error = _resolve_path(working_directory, directory)
    if absolute_directory is None:
        return error
    if not os.path.exists(absolute_directory):
        return f"Error: '{directory or '.'}' does not exist."
    if not os.path.isdir(absolute_directory):
        return f"Error: '{directory or '.'}' is not a directory."

    lines: list[str] = []
    for name in sorted(os.listdir(absolute_directory)):
        path = os.path.join(absolute_directory, name)
        is_directory = os.path.isdir(path)
        size = os.path.getsize(path) if os.path.isfile(path) else 0
        lines.append(f"- {name}: {size} bytes, is_directory: {is_directory}")
    return "\n".join(lines) if lines else "(empty directory)"


get_files_info_schema = {
    "name": "get_files_info",
    "description": "List files and directories inside a working directory path, including file sizes.",
    "parameters": {
        "type": "object",
        "properties": {
            "directory": {
                "type": "string",
                "description": "Relative directory path inside the working directory. Defaults to the working directory root.",
            }
        },
    },
}
