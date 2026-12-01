# Project Guidance

## Purpose

Generate and review software test cases for an optical lens quality control system.

## Architecture

- Google ADK 2.x Workflow.
- Three specialized LLM agents.
- Five deterministic nodes.
- Parallel review with JoinNode.
- Maximum three drafts.
- Maximum concurrency of two.
- Pydantic output schemas.
- Ukrainian output language.

## Development Rules

- Preserve the configured Gemini model.
- Preserve structured output contracts.
- Do not introduce unconfirmed functional requirements.
- Keep feedback loops bounded.
- Never commit API keys or .env files.
- Do not overwrite recorded experimental results without explicit approval.
- Do not deploy cloud resources without explicit approval.

## Validation

```bash
uv run pytest -q tests/unit
agents-cli lint
```

Unit tests use ScriptedLlm and do not require Gemini API calls.

## Evaluation

The eval directory contains the Team versus Solo experiment.
Recorded results and approved quality scores must remain unchanged.
