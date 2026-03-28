from __future__ import annotations

import os
from typing import Optional


def _resolve_path(working_directory: str, file_path: str) -> tuple[str, str] | tuple[None, str]:
    base = os.path.abspath(working_directory)
    target = os.path.abspath(os.path.join(base, file_path))
    try:
        if os.path.commonpath([base, target]) != base:
            return None, f"Error: '{file_path}' is not in the working directory."
    except ValueError:
        return None, f"Error: '{file_path}' is not in the working directory."
    return target, ""


def get_file_content(working_directory: str, file_path: str) -> str:
    absolute_file_path, error = _resolve_path(working_directory, file_path)
    if absolute_file_path is None:
        return error
    if not os.path.exists(absolute_file_path):
        return f"Error: '{file_path}' does not exist."
    if not os.path.isfile(absolute_file_path):
        return f"Error: '{file_path}' is not a file."

    with open(absolute_file_path, "r", encoding="utf-8") as file:
        return file.read()


get_file_content_schema = {
    "name": "get_file_content",
    "description": "Read the full contents of a file in the working directory.",
    "parameters": {
        "type": "object",
        "properties": {
            "file_path": {
                "type": "string",
                "description": "Relative path to the file inside the working directory.",
            }
        },
        "required": ["file_path"],
    },
}
