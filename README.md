# 🧠 FREE AI CLI FOR MAC OS

AI-powered terminal command generator for macOS.

![terminal](https://i.ibb.co/r2vtSfWP/ai-cli.png)
## What it does

Describe what you want to do in natural language, and AI will generate the terminal command for you. After execution, AI can explain the results.
It also scans your mac for all available commands and packages and seves the to a json file, so ai can generate the prompt based on your tools.

## Installation

```bash
git clone https://github.com/BitFields0/ai-cli.git
cd ai-cli
pip install -e .
```

## Setup

1. Get an API key from [OpenRouter](https://openrouter.ai/keys)
2. Set the environment variable:

```bash
export OPENROUTER_API_KEY="your-api-key-here"
```

Add to your `~/.zshrc` or `~/.bashrc` to persist:

```bash
echo 'export OPENROUTER_API_KEY="your-api-key-here"' >> ~/.zshrc
```

3. Discover available tools:

```bash
ai-discover
```

## Usage

```bash
# Interactive mode
ai "list all files in current directory"

# Auto-execute
ai -y "show disk usage"

# Use specific model
ai -m anthropic/claude-3-haiku "find python files"
```

## Commands

| Command | Description |
|---------|-------------|
| `ai` | Generate and run commands |
| `ai-discover` | Scan system for available tools |

## Options

| Flag | Description |
|------|-------------|
| `-y, --yes` | Execute without confirmation |
| `-e, --execute` | Execute immediately |
| `-m, --model` | Specify AI model |
| `-v, --version` | Show version |

## How it works

1. You describe what you want in natural language
2. AI generates the appropriate terminal command
3. Review and execute (or edit) the command
4. Optionally, AI explains the output

## Requirements

- Python 3.9+
- macOS (tested on Apple Silicon)
- OpenRouter API key

## License

MIT
