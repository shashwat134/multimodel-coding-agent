from __future__ import annotations

import argparse
import os
import copy
from typing import Any

import anthropic

from functions.call_function import call_function
from functions.get_file_content import get_file_content_schema
from functions.get_files_info import get_files_info_schema
from functions.run_python_file import run_python_file_schema
from functions.write_file import write_file_schema
import config

def adapt_to_anthropic(schema: dict) -> dict:
    # Anthropic uses "input_schema" instead of JSON schema "parameters" attribute
    adapted = copy.deepcopy(schema)
    parameters = adapted.pop("parameters", {})
    adapted["input_schema"] = parameters
    return adapted

def build_tools() -> list[dict[str, Any]]:
    return [
        adapt_to_anthropic(get_files_info_schema),
        adapt_to_anthropic(get_file_content_schema),
        adapt_to_anthropic(write_file_schema),
        adapt_to_anthropic(run_python_file_schema),
    ]

# Mocks the structure the call_function dispatcher expects from Gemini
class MockFunctionCall:
    def __init__(self, name: str, args: dict):
        self.name = name
        self.args = args

def run_agent(prompt: str, working_directory: str, model: str, verbose: bool) -> str:
    if not config.ANTHROPIC_API_KEY:
        raise RuntimeError("ANTHROPIC_API_KEY is not set in environment or .env.")

    client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)
    
    messages = [
        {"role": "user", "content": prompt},
    ]
    tools = build_tools()

    max_turns = 25
    for turn in range(max_turns):
        response = client.messages.create(
            model=model,
            max_tokens=4096,
            system=config.SYSTEM_PROMPT,
            messages=messages,
            tools=tools,
        )

        # Re-attach the assistant's action plan outputs to the history
        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason != "tool_use":
            # Execution finished - just extract the text blocks
            text_blocks = [block.text for block in response.content if block.type == 'text']
            return "\n".join(text_blocks) or "No response text returned."

        # Compute tool results
        tool_results = []
        for block in response.content:
            if block.type == 'tool_use':
                mock_call = MockFunctionCall(name=block.name, args=block.input)
                function_result = call_function(
                    mock_call,
                    verbose=verbose,
                    working_directory=working_directory,
                )
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": str(function_result)
                })
        
        # Format the system response data back to Claude
        messages.append({
            "role": "user",
            "content": tool_results
        })

    return "Agent stopped after reaching the maximum number of tool-use turns."

def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Anthropic/Claude coding agent.")
    parser.add_argument("prompt", nargs="*", help="Task for the agent")
    parser.add_argument(
        "--working-directory",
        default=config.DEFAULT_WORKING_DIRECTORY,
        help="Directory the agent is allowed to inspect and modify.",
    )
    parser.add_argument(
        "--model",
        default=config.DEFAULT_ANTHROPIC_MODEL,
        help="Claude model name to use.",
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
