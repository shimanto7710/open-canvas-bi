# OpenCanvas BI

A multi-agent AI-powered business intelligence platform. The project is currently in development; its planned capabilities include natural-language database queries, knowledge retrieval, analytics, visualization and multi-agent investigations. The local Python service and core workflows are developed first; FastAPI is deferred to the production-readiness phase immediately before AWS deployment.

## Development setup

Prerequisites: Git, [uv](https://docs.astral.sh/uv/), and Docker with Compose.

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

## Local database

For a first-time setup, copy `.env.example` to `.env` and set your own passwords for all four database roles. Keep `.env` private.

```bash
cp .env.example .env
# Edit .env and set the passwords before continuing.
docker compose up -d
```

Once PostgreSQL is ready, initialize roles, enable pgvector, apply migrations, and grant table-specific analytics and knowledge access in this order:

```bash
uv run python -m scripts.init_db
uv run alembic upgrade head
uv run python -m scripts.init_db --grant-business-access --grant-knowledge-access
uv run python -m app.database.connection
```

The connection check runs a read-only `SELECT 1`. The configured host port is 5433 by default. For subsequent sessions, `docker compose up -d` is enough; run Alembic again when new migrations are introduced. Docker volumes preserve roles, tables and data.

## Dataset

The primary data source is the [Olist Brazilian E-Commerce public dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), a historical anonymized dataset. Download and extract its CSV files into `data/`. The raw source files are not tracked in Git. Synthetic evaluation fixtures will be kept separate.

### Import business data

After completing the database setup above and downloading the Olist CSVs into `data/`, run:

```bash
uv run python -m scripts.ingest_olist
```

The script imports the eight core tables in a single transaction using batches of 5,000 rows. It requires empty business tables and refuses to overwrite an existing import. The initial import contains 550,761 records; geolocation is deferred.

## Project roadmap

See [PROJECT_PLAN.md](PROJECT_PLAN.md) for the architecture and development roadmap, and [PROJECT_STATUS.md](PROJECT_STATUS.md) for current progress.
