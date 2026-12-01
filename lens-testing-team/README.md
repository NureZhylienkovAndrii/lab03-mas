# Lens Quality Testing Team

Multi-agent test case generation and review for optical lens quality control.

Version: 1.0.0.

## Setup

```bash
uv sync
cp .env.example .env
```

Set your GEMINI_API_KEY in .env.

## Commands

```bash
agents-cli playground
uv run pytest -q tests/unit
uv run python -m eval.run_experiment
uv run python -m eval.analyze_results
agents-cli lint
```

## Documentation

- [Main README](../README.md)
- [MAS-CARD](../MAS-CARD.md)
- [Laboratory report](../docs/lab03-report.pdf)
- [Experiment results](eval/evaluated-results.csv)
- [Summary](eval/summary.json)

The project is intended for local execution.
Cloud deployment and A2A interoperability were not evaluated.
