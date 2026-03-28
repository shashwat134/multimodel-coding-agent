from __future__ import annotations

import argparse
import os
import json
from typing import Any

from openai import OpenAI

from functions.call_function import call_function
from functions.get_file_content import get_file_content_schema
from functions.get_files_info import get_files_info_schema
from functions.run_python_file import run_python_file_schema
from functions.write_file import write_file_schema
import config

def build_tools() -> list[dict[str, Any]]:
    return [
        {"type": "function", "function": get_files_info_schema},
        {"type": "function", "function": get_file_content_schema},
        {"type": "function", "function": write_file_schema},
        {"type": "function", "function": run_python_file_schema},
    ]

# Mocks the structure the call_function dispatcher expects from Gemini
class MockFunctionCall:
    def __init__(self, name: str, args: dict):
        self.name = name
        self.args = args

def run_agent(prompt: str, working_directory: str, model: str, verbose: bool) -> str:
    if not config.OPENAI_API_KEY:
        raise RuntimeError("OPENAI_API_KEY is not set in environment or .env.")

    client = OpenAI(api_key=config.OPENAI_API_KEY)
    
    messages = [
        {"role": "system", "content": config.SYSTEM_PROMPT},
        {"role": "user", "content": prompt},
    ]
    tools = build_tools()

    max_turns = 25
    for turn in range(max_turns):
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            tools=tools,
            tool_choice="auto",
        )

        message = response.choices[0].message
        
        # Append the assistant message exactly as received for continuous flow
        messages.append(message.model_dump(exclude_unset=True))

        if not message.tool_calls:
            return message.content or "No response text returned."

        for tool_call in message.tool_calls:
            # Reconstruct the tool arguments since OpenAI returns string JSON
            args = json.loads(tool_call.function.arguments)
            mock_call = MockFunctionCall(name=tool_call.function.name, args=args)
            
            function_result = call_function(
                mock_call,
                verbose=verbose,
                working_directory=working_directory,
            )
            
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": str(function_result),
            })
            
    return "Agent stopped after reaching the maximum number of tool-use turns."

def main() -> None:
    parser = argparse.ArgumentParser(description="Run the OpenAI coding agent.")
    parser.add_argument("prompt", nargs="*", help="Task for the agent")
    parser.add_argument(
        "--working-directory",
        default=config.DEFAULT_WORKING_DIRECTORY,
        help="Directory the agent is allowed to inspect and modify.",
    )
    parser.add_argument(
        "--model",
        default=config.DEFAULT_OPENAI_MODEL,
        help="OpenAI model name to use.",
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
