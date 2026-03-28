# Agentic AI Coding Agent

A powerful, multi-model command-line autonomous coding agent capable of building applications, debugging code, and interacting with the local filesystem seamlessly. 

This project contains:
- A dynamic command-line coding assistant powered by **Gemini**, **OpenAI**, or **Claude**.
- A smart central configuration system using `.env` for secure credential management.
- Dynamic filesystem tools for listing, reading, writing, and executing Python files securely within designated workspaces.
- Pre-installed third-party libraries (`requests`, `beautifulsoup4`) allowing the agent to perform external web scraping tasks autonomously.

## Project Overview

This is an advanced Agentic AI Coding Agent built in Python. It leverages LLMs to act as an autonomous coding assistant capable of interacting with the local filesystem and executing Python code. The agent operates within a general-purpose workspace, capable of answering programming queries, initializing codebases, and debugging existing applications safely.

The architecture consists of three main components:
1. **The Core Engines (`main.py`, `main_openai.py`, `main_claude.py`)**: The entry points that initialize the AI clients, configure them with system prompts, and map function definitions. They run an iterative event loop where they pass prompts to the AI and act as an intermediary for physical system interactions.
2. **The Environment Configuration (`config.py`)**: Centralizes all environmental state logic. It dictates the bounding box rules for the agent, limits its permissions, and securely imports API keys using `python-dotenv`.
3. **The Local Tools (`functions/`)**: This directory acts as the agent's interactive toolkit. It contains local sandbox logic dictating how the AI can actually manipulate things (reading structures, creating directories, and safely testing Python scripts via subprocess outputs).

## Project layout

```text
agentic_ai_coding_agent_project/
├── main.py                 # Core application loop for Gemini.
├── main_claude.py          # Core application loop for Anthropic Claude.
├── main_openai.py          # Core application loop for OpenAI GPT.
├── pyproject.toml          # Python project dependencies configuration.
├── config.py               # Security and global settings initializer.
├── .env                    # Environment variables (API Keys).
├── .gitignore              # Git ignore configurations (hides pycache and .env).
├── README.md               # Project documentation.
├── calculator/             # An example application workspace to test the AI on.
└── functions/              # External tools (function calling) accessible to the agent.
    ├── __init__.py         
    ├── call_function.py    # Dispatches agent requests to the actual local python tools.
    ├── get_file_content.py # Tool: Read specific files in a given directory safely. 
    ├── get_files_info.py   # Tool: List the components/contents of a given codebase directory.
    ├── run_python_file.py  # Tool: Executes python code in a secure subprocess and fetches stdout/stderr.
    └── write_file.py       # Tool: Create and modify new files in the local filesystem.
```

## Setup

1. Install the required dependencies. The easiest way to configure the environment is using [uv](https://docs.astral.sh/uv/):
```bash
uv sync 
```

2. Create a `.env` file in the root directory and populate it with your preferred model's API keys:
```env
GEMINI_API_KEY="your_api_key_here"
OPENAI_API_KEY="your_api_key_here"
ANTHROPIC_API_KEY="your_api_key_here"
```

3. Run the agent natively through the terminal! It will automatically default your workspace to a `workspace/` directory allowing it to create projects from scratch securely.
```bash
# Using Gemini (Default)
python main.py "Build a web scraper to get news headlines and save them to a json file."

# Using Anthropic Claude
python main_claude.py "Build a web scraper to get news headlines and save them to a json file."

# Using OpenAI
python main_openai.py "Build a web scraper to get news headlines and save them to a json file."
```

You can target an *existing* project by passing the `--working-directory` argument:
```bash
python main_openai.py "Read my tests.py file and explain how it checks my logic." --working-directory calculator
```

## Example prompts

- `Initialize a new react application using standard Python subprocesses.`
- `Write a script that uses requests and bs4 to retrieve all H1 tags from wikipedia.`
- `Read every file in the calculator directory and write a markdown architectural design document explaining how the mathematical states are updated.`
