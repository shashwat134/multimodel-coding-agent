from __future__ import annotations

from typing import Any

from functions.get_file_content import get_file_content
from functions.get_files_info import get_files_info
from functions.run_python_file import run_python_file
from functions.write_file import write_file


def call_function(function_call_part: Any, verbose: bool = False, working_directory: str = "calculator") -> str:
    name = getattr(function_call_part, "name", "")
    args = dict(getattr(function_call_part, "args", {}) or {})

    if verbose:
        print(f"Calling {name} with args: {args}")
    else:
        print(f"Calling function {name}")

    if name == "get_files_info":
        return get_files_info(working_directory=working_directory, **args)
    if name == "get_file_content":
        return get_file_content(working_directory=working_directory, **args)
    if name == "write_file":
        return write_file(working_directory=working_directory, **args)
    if name == "run_python_file":
        return run_python_file(working_directory=working_directory, **args)
    return f"Error: unknown function '{name}'."
