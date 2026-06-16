"""OpenRouter API client for command generation."""

import json
import os
import sys
import threading
import time
from pathlib import Path
from typing import Optional

import requests

OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"
DEFAULT_MODEL = "openai/gpt-4o-mini"
TOOLS_FILE = Path.home() / ".config" / "ai" / "tools.json"

CYAN = "\033[36m"
DIM = "\033[2m"
RESET = "\033[0m"


class Spinner:
    def __init__(self):
        self.running = False
        self.thread = None
        self.frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
        self.index = 0

    def start(self, message: str = "Thinking"):
        self.running = True
        self.message = message
        self.thread = threading.Thread(target=self._spin, daemon=True)
        self.thread.start()

    def _spin(self):
        while self.running:
            sys.stdout.write(f"\r{CYAN}{self.frames[self.index]} {self.message}...{RESET}")
            sys.stdout.flush()
            self.index = (self.index + 1) % len(self.frames)
            time.sleep(0.08)

    def stop(self, message: str = ""):
        self.running = False
        if self.thread:
            self.thread.join()
        sys.stdout.write(f"\r{' ' * (len(self.message) + 10)}\r")
        sys.stdout.flush()
        if message:
            print(f"{CYAN}✓{RESET} {message}")

SYSTEM_PROMPT_TEMPLATE = """You are a terminal command generator. Your ONLY job is to output terminal commands.

Rules:
- Output ONLY the command(s) to execute, nothing else
- No explanations, no markdown, no code fences, no comments
- If multiple commands are needed, separate them with newlines
- Use standard Unix/macOS commands
- Prefer safe, reversible operations when possible
- If the request is ambiguous, choose the most reasonable interpretation
- For destructive operations, add a comment warning at the top
- Use the available tools when appropriate

Available tools on this system:
{tools_list}

Example input: "list all files in current directory"
Example output: ls -la

Example input: "find all python files larger than 1MB"
Example output: find . -name "*.py" -size +1M

Example input: "delete all log files"  
Example output: # WARNING: This will delete files
find . -name "*.log" -delete"""


def get_discovered_tools() -> list[str]:
    """Load discovered tools from cache file.
    
    Returns:
        List of tool names
    """
    if not TOOLS_FILE.exists():
        return []
    
    try:
        with open(TOOLS_FILE) as f:
            data = json.load(f)
        return [tool["name"] for tool in data.get("tools", [])]
    except (json.JSONDecodeError, KeyError):
        return []


def get_system_prompt() -> str:
    """Build system prompt with discovered tools.
    
    Returns:
        System prompt string
    """
    tools = get_discovered_tools()
    if tools:
        tools_list = ", ".join(tools[:200])
        if len(tools) > 200:
            tools_list += f" (and {len(tools) - 200} more)"
    else:
        tools_list = "Run 'ai-discover' first to populate this list."
    
    return SYSTEM_PROMPT_TEMPLATE.format(tools_list=tools_list)


def get_api_key() -> Optional[str]:
    """Get OpenRouter API key from environment."""
    return os.environ.get("OPENROUTER_API_KEY")


def generate_command(prompt: str, api_key: str, model: str = None) -> str:
    if model is None:
        model = os.environ.get("AI_MODEL", DEFAULT_MODEL)
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/ai-cli",
        "X-Title": "AI CLI",
    }
    
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": get_system_prompt()},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.3,
        "max_tokens": 500,
    }
    
    spinner = Spinner()
    spinner.start("Generating")
    
    try:
        response = requests.post(
            OPENROUTER_API_URL,
            headers=headers,
            json=payload,
            timeout=30,
        )
    finally:
        spinner.stop()
    
    if not response.ok:
        error_detail = ""
        try:
            error_data = response.json()
            if "error" in error_data:
                error_detail = f" - {error_data['error'].get('message', '')}"
        except Exception:
            pass
        raise ValueError(f"API error {response.status_code}{error_detail}")
    
    response.raise_for_status()
    
    data = response.json()
    
    if "choices" not in data or not data["choices"]:
        raise ValueError("No choices in API response")
    
    content = data["choices"][0]["message"]["content"].strip()
    
    if content.startswith("```"):
        lines = content.split("\n")
        if lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        content = "\n".join(lines)
    
    return content


EXPLAIN_SYSTEM_PROMPT = """You are a helpful assistant that explains terminal command output.
The user ran a command and got this output. Explain it clearly and concisely.
- Use plain language, not jargon
- Highlight important information
- If there are errors, explain what they mean and how to fix them
- Keep explanations brief but useful"""


def explain_result(command: str, output: str, api_key: str, model: str = None) -> str:
    if not output.strip():
        return "Command produced no output."
    
    if model is None:
        model = os.environ.get("AI_MODEL", DEFAULT_MODEL)
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/ai-cli",
        "X-Title": "AI CLI",
    }
    
    user_msg = f"Command: {command}\n\nOutput:\n{output[:3000]}"
    
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": EXPLAIN_SYSTEM_PROMPT},
            {"role": "user", "content": user_msg},
        ],
        "temperature": 0.3,
        "max_tokens": 1000,
    }
    
    spinner = Spinner()
    spinner.start("Explaining")
    
    try:
        response = requests.post(
            OPENROUTER_API_URL,
            headers=headers,
            json=payload,
            timeout=30,
        )
    finally:
        spinner.stop()
    
    if not response.ok:
        return "Could not explain output."
    
    data = response.json()
    
    if "choices" not in data or not data["choices"]:
        return "Could not explain output."
    
    return data["choices"][0]["message"]["content"].strip()