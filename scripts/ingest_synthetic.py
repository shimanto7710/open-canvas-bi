"""Import deterministic JSON fixtures into the isolated evaluation database."""

import json
from pathlib import Path

from sqlalchemy import insert, text

import app.database.models  # noqa: F401
from app.core.config import DatabaseSettings
from app.database.base import Base
from app.database.connection import create_database_engine
from scripts.ingest_olist import convert_row, count_table

FIXTURE_PATH = Path(__file__).resolve().parents[1] / "tests/fixtures/business_data.json"
EVALUATION_DATABASE = "opencanvas_eval"
# Insert parent tables before tables that reference them.
FIXTURE_TABLES = ("customers", "orders", "order_payments")


def ingest(fixture_path: Path = FIXTURE_PATH) -> dict[str, int]:
    settings = DatabaseSettings()
    if settings.postgres_db != EVALUATION_DATABASE:
        raise RuntimeError(
            f"Synthetic data may only be imported into {EVALUATION_DATABASE}."
        )

    fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
    engine = create_database_engine(settings)
    try:
        with engine.begin() as connection:
            if (
                connection.scalar(text("SELECT current_database()"))
                != EVALUATION_DATABASE
            ):
                raise RuntimeError("Connected to the wrong database; import refused.")

            occupied = [
                table.name
                for table in Base.metadata.sorted_tables
                if count_table(connection, table)
            ]
            if occupied:
                raise RuntimeError(
                    "Import requires empty business tables; no data was changed. "
                    f"Non-empty tables: {', '.join(occupied)}"
                )

            counts = {}
            for name in FIXTURE_TABLES:
                table = Base.metadata.tables[name]
                # Normalize JSON values to reuse the existing model-based converter.
                rows = [
                    convert_row(
                        table,
                        {
                            key: "" if value is None else str(value)
                            for key, value in row.items()
                        },
                    )
                    for row in fixture[name]
                ]
                if rows:
                    connection.execute(insert(table), rows)
                counts[name] = count_table(connection, table)
                if counts[name] != len(rows):
                    raise RuntimeError(f"Row count mismatch for {name}")
            return counts
    finally:
        engine.dispose()


if __name__ == "__main__":
    counts = ingest()
    for table, count in counts.items():
        print(f"Loaded {table}: {count:,}")
    print(f"Synthetic import committed successfully: {sum(counts.values()):,} records.")
