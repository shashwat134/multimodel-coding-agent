from __future__ import annotations

import os


def _resolve_path(working_directory: str, file_path: str) -> tuple[str, str] | tuple[None, str]:
    base = os.path.abspath(working_directory)
    target = os.path.abspath(os.path.join(base, file_path))
    try:
        if os.path.commonpath([base, target]) != base:
            return None, f"Error: '{file_path}' is not in the working directory."
    except ValueError:
        return None, f"Error: '{file_path}' is not in the working directory."
    return target, ""


def write_file(working_directory: str, file_path: str, content: str) -> str:
    absolute_file_path, error = _resolve_path(working_directory, file_path)
    if absolute_file_path is None:
        return error

    parent_dir = os.path.dirname(absolute_file_path)
    if parent_dir:
        os.makedirs(parent_dir, exist_ok=True)
    with open(absolute_file_path, "w", encoding="utf-8") as file:
        file.write(content)
    return f"Wrote {len(content)} characters to '{file_path}'."


write_file_schema = {
    "name": "write_file",
    "description": "Write or overwrite a file inside the working directory, creating parent directories if needed.",
    "parameters": {
        "type": "object",
        "properties": {
            "file_path": {
                "type": "string",
                "description": "Relative file path inside the working directory.",
            },
            "content": {
                "type": "string",
                "description": "Text content to write into the file.",
            },
        },
        "required": ["file_path", "content"],
    },
}
