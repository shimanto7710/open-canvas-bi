"""Import the eight core Olist business tables in a single transaction."""

import csv
from collections.abc import Iterator
from datetime import datetime
from decimal import Decimal
from itertools import batched
from pathlib import Path

from sqlalchemy import DateTime, Integer, Numeric, Table, func, insert, select
from sqlalchemy.engine import Connection

import app.database.models  # noqa: F401
from app.core.config import DatabaseSettings
from app.database.base import Base
from app.database.connection import create_database_engine

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
BATCH_SIZE = 5_000

# Parent tables must be loaded before their foreign-key dependents.
SOURCES = (
    ("categories", "product_category_name_translation.csv"),
    ("customers", "olist_customers_dataset.csv"),
    ("sellers", "olist_sellers_dataset.csv"),
    ("products", "olist_products_dataset.csv"),
    ("orders", "olist_orders_dataset.csv"),
    ("order_items", "olist_order_items_dataset.csv"),
    ("order_payments", "olist_order_payments_dataset.csv"),
    ("order_reviews", "olist_order_reviews_dataset.csv"),
)
PRODUCT_COLUMN_MAPPING = {
    "product_name_length": "product_name_lenght",
    "product_description_length": "product_description_lenght",
}


def read_csv(filename: str, data_dir: Path = DATA_DIR) -> Iterator[dict[str, str]]:
    """Stream source records as dictionaries without loading the entire CSV."""
    with (data_dir / filename).open(encoding="utf-8-sig", newline="") as file:
        yield from csv.DictReader(file)


def category_rows(data_dir: Path) -> Iterator[dict[str, str | None]]:
    """Preserve categories even when no English translation is available."""
    translations = {
        row["product_category_name"]: row["product_category_name_english"]
        for row in read_csv("product_category_name_translation.csv", data_dir)
    }
    product_categories = {
        row["product_category_name"]
        for row in read_csv("olist_products_dataset.csv", data_dir)
        if row["product_category_name"]
    }
    for name in sorted(translations.keys() | product_categories):
        yield {
            "product_category_name": name,
            "product_category_name_english": translations.get(name),
        }


def convert_row(
    table: Table, row: dict[str, str], column_mapping: dict[str, str] | None = None
) -> dict[str, object]:
    """Convert CSV strings using the SQLAlchemy model's column types."""
    mapping = column_mapping or {}
    result: dict[str, object] = {}
    for column in table.columns:
        value = row[mapping.get(column.name, column.name)]
        if value == "":
            if not column.nullable:
                raise ValueError(f"Missing required value: {table.name}.{column.name}")
            result[column.name] = None
        elif isinstance(column.type, Integer):
            number = Decimal(value)
            if number != number.to_integral_value():
                raise ValueError(f"Non-integral number: {table.name}.{column.name}")
            result[column.name] = int(number)
        elif isinstance(column.type, Numeric):
            result[column.name] = Decimal(value)
        elif isinstance(column.type, DateTime):
            result[column.name] = datetime.fromisoformat(value)
        else:
            result[column.name] = value
    return result


def count_table(connection: Connection, table: Table) -> int:
    return connection.scalar(select(func.count()).select_from(table)) or 0


def import_table(connection: Connection, table: Table, data_dir: Path) -> int:
    filename = dict(SOURCES)[table.name]
    if table.name == "categories":
        rows = category_rows(data_dir)
    else:
        mapping = PRODUCT_COLUMN_MAPPING if table.name == "products" else None
        rows = (
            convert_row(table, row, mapping) for row in read_csv(filename, data_dir)
        )

    imported = 0
    for batch in batched(rows, BATCH_SIZE):
        connection.execute(insert(table), list(batch))
        imported += len(batch)

    if count_table(connection, table) != imported:
        raise RuntimeError(f"Row count mismatch for {table.name}")
    return imported


def ingest(data_dir: Path = DATA_DIR) -> dict[str, int]:
    """Load into empty tables only; roll back the entire import on failure."""
    engine = create_database_engine(DatabaseSettings())
    tables = [Base.metadata.tables[name] for name, _ in SOURCES]
    try:
        with engine.begin() as connection:
            occupied = [
                table.name for table in tables if count_table(connection, table)
            ]
            if occupied:
                raise RuntimeError(
                    "Import requires empty business tables; no data was changed. "
                    f"Non-empty tables: {', '.join(occupied)}"
                )

            counts = {}
            for table in tables:
                counts[table.name] = import_table(connection, table, data_dir)
                print(f"Loaded {table.name}: {counts[table.name]:,}", flush=True)
        return counts
    finally:
        engine.dispose()


if __name__ == "__main__":
    counts = ingest()
    print(f"Import committed successfully: {sum(counts.values()):,} records.")
