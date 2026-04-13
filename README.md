# Agentic

A small experimental Python project exploring agent-based workflows using the Google ADK and Gemini models.

## Overview

This repository demonstrates agent orchestration patterns across two learning tracks:

- `backend/src/day1`: basic prompt-to-action and multi-agent coordination examples
- `backend/src/day2`: custom tools, long-running helpers, and more advanced agent loops

The code is designed as a learning playground for building agents with `google-adk`, custom functions, and sequential/loop-based execution flows.

## Requirements

- Python 3.9+
- `python-dotenv`
- `google-adk`
- `ipython`

Install dependencies with:

```bash
python -m pip install -r requirements.txt
```

## Environment

Create a `.env` file at the repository root with your Gemini API key:

```env
GEMINI_API_KEY=your_api_key_here
```

## Project Structure

- `backend/`: Python package root
- `backend/src/day1/`: day 1 experiments
  - `day1a/`: prompt-to-action style agent examples
  - `day1b/`: workflow patterns like sequential and loop agents
- `backend/src/day2/`: day 2 experiments
  - `day2a/`: custom tools, session helpers, and tool-driven agents
  - `day2b/`: advanced connector and long-running examples

## Running Examples

Run example modules from the repository root with `python -m`.

Example:

```bash
python -m backend.src.day2.day2a.custom_tools
```

Other modules can be executed similarly, for example:

```bash
python -m backend.src.day1.day1b.loop_workflow
python -m backend.src.day1.day1b.multi_agents
python -m backend.src.day1.day1b.sequential_agent
python -m backend.src.day1.day1a.prompt_to_action
```

## Notes

- The examples rely on Google ADK agent classes like `Agent`, `LoopAgent`, and `SequentialAgent`.
- Most example scripts load the Gemini API key from environment variables using `python-dotenv`.
- This repository is intended for experimentation rather than production deployment.

## Author

Created by Laxman Dongre.
