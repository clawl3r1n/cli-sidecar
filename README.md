# CLI Sidecar 🏎️

A terminal "Split View" wrapper for your favorite AI coding agents (Claude, Gemini, etc.).

## The Concept
- **Left Pane**: Your agent works (runs the command you specify).
- **Right Pane**: An "AI Teacher" watches the output and suggests relevant learnings, best practices, or optimizations in real-time.

It's like pair programming with a senior engineer who whispers helpful tips while the junior engineer does the work.

## Features
- **Wrapper**: Run any CLI command inside the sidecar (`python main.py claude`).
- **Real-time Analysis**: Streams the output to an LLM (OpenAI/Anthropic) to generate context-aware tips.
- **TUI**: Beautiful split-pane terminal UI using Textual.

## Installation

```bash
git clone https://github.com/clawl3r1n/cli-sidecar.git
cd cli-sidecar
pip install -r requirements.txt
```

## Configuration
You need an OpenAI API Key (or compatible LLM) for the analysis engine.
```bash
export OPENAI_API_KEY="sk-..."
```

## Usage

Wrap any command:
```bash
python main.py "ping google.com"
```

Wrap an AI agent (mock example):
```bash
python main.py "python mock_agent.py"
```

## Architecture
- `main.py`: The Textual TUI application.
- `analyzer.py`: Sends chunks of stdout to the LLM for analysis.
