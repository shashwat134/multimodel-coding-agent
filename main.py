from __future__ import annotations

import argparse
import os
from typing import Any

from google import genai
from google.genai import types

from functions.call_function import call_function
from functions.get_file_content import get_file_content_schema
from functions.get_files_info import get_files_info_schema
from functions.run_python_file import run_python_file_schema
from functions.write_file import write_file_schema
import config


def build_tools() -> list[types.Tool]:
    return [
        types.Tool(
            function_declarations=[
                get_files_info_schema,
                get_file_content_schema,
                write_file_schema,
                run_python_file_schema,
            ]
        )
    ]


def extract_function_calls(response: Any) -> list[Any]:
    calls = []
    candidates = getattr(response, "candidates", None) or []
    if not candidates:
        return calls

    content = candidates[0].content
    for part in getattr(content, "parts", []) or []:
        function_call = getattr(part, "function_call", None)
        if function_call:
            calls.append(function_call)
    return calls


def run_agent(prompt: str, working_directory: str, model: str, verbose: bool) -> str:
    if not config.GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY is not set in environment or .env.")

    client = genai.Client(api_key=config.GEMINI_API_KEY)
    config_obj = types.GenerateContentConfig(
        system_instruction=config.SYSTEM_PROMPT,
        tools=build_tools(),
        tool_config=types.ToolConfig(
            function_calling_config=types.FunctionCallingConfig(mode="AUTO")
        ),
    )

    history = [
        types.Content(role="user", parts=[types.Part(text=prompt)]),
    ]

    max_turns = 25
    for turn in range(max_turns):
        response = client.models.generate_content(
            model=model,
            contents=history,
            config=config_obj,
        )

        function_calls = extract_function_calls(response)
        if not function_calls:
            text = getattr(response, "text", None)
            if text:
                return text.strip()
            # Fallback: collect any text parts if .text is unavailable.
            text_parts = []
            for part in response.candidates[0].content.parts:
                if getattr(part, "text", None):
                    text_parts.append(part.text)
            return "\n".join(text_parts).strip() if text_parts else "No response text returned."

        history.append(response.candidates[0].content)

        for function_call in function_calls:
            function_result = call_function(
                function_call,
                verbose=verbose,
                working_directory=working_directory,
            )
            history.append(
                types.Content(
                    role="user",
                    parts=[
                        types.Part.from_function_response(
                            id=getattr(function_call, "id", None),
                            name=function_call.name,
                            response={"result": function_result},
                        )
                    ],
                )
            )
    return "Agent stopped after reaching the maximum number of tool-use turns."


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Gemini coding agent.")
    parser.add_argument("prompt", nargs="*", help="Task for the agent")
    parser.add_argument(
        "--working-directory",
        default=config.DEFAULT_WORKING_DIRECTORY,
        help="Directory the agent is allowed to inspect and modify.",
    )
    parser.add_argument(
        "--model",
        default=config.DEFAULT_GEMINI_MODEL,
        help="Gemini model name to use.",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Print tool-call details.",
    )
    args = parser.parse_args()

    prompt = " ".join(args.prompt).strip()
    if not prompt:
        prompt = input("What should the agent do? ").strip()

    if not prompt:
        raise SystemExit("A prompt is required.")

    result = run_agent(
        prompt=prompt,
        working_directory=args.working_directory,
        model=args.model,
        verbose=args.verbose,
    )
    print(result)


if __name__ == "__main__":
    main()
