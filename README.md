# OpenCanvas BI

A multi-agent AI-powered business intelligence platform. The project is currently in development; its planned capabilities include natural-language database queries, knowledge retrieval, analytics, visualization and multi-agent investigations.

## Development setup

Prerequisites: Git and [uv](https://docs.astral.sh/uv/).

From the project directory, install the pinned Python version and synchronize dependencies:

```bash
uv python install 3.12
uv sync --locked
```

## Testing and code quality

```bash
uv run python -m pytest
uv run ruff check .
uv run ruff format --check .
```

The CI workflow runs these checks on pushes and pull requests in GitHub Actions.

## Project roadmap

See [PROJECT_PLAN.md](PROJECT_PLAN.md) for the architecture and development roadmap, and [PROJECT_STATUS.md](PROJECT_STATUS.md) for current progress.
