from sqlalchemy import inspect
from sqlalchemy.engine import Engine

from app.database.connection import create_analytics_engine

BUSINESS_TABLES = {
    "categories",
    "customers",
    "products",
    "sellers",
    "orders",
    "order_items",
    "order_payments",
    "order_reviews",
}


def discover_tables(engine: Engine) -> list[str]:
    inspector = inspect(engine)
    tables = inspector.get_table_names(schema="public")

    return sorted(BUSINESS_TABLES.intersection(tables))


def discover_columns(engine: Engine, table_name: str) -> list[dict]:
    if table_name not in BUSINESS_TABLES:
        raise ValueError("Unauthorized table")

    inspector = inspect(engine)
    columns = inspector.get_columns(table_name, schema="public")

    return [
        {
            "name": column["name"],
            "type": str(column["type"]),
            "nullable": column["nullable"],
        }
        for column in columns
    ]


def discover_keys(engine: Engine, table_name: str) -> dict:
    if table_name not in BUSINESS_TABLES:
        raise ValueError("Unauthorized table")

    inspector = inspect(engine)

    return {
        "primary_key": inspector.get_pk_constraint(table_name, schema="public")[
            "constrained_columns"
        ],
        "foreign_keys": inspector.get_foreign_keys(table_name, schema="public"),
    }


def discover_schema(engine: Engine) -> dict:
    schema = {}

    for table in discover_tables(engine):
        schema[table] = {
            "columns": discover_columns(engine, table),
            **discover_keys(engine, table),
        }

    return schema


if __name__ == "__main__":
    engine = create_analytics_engine()

    try:
        print(discover_tables(engine))
        print(discover_columns(engine, "orders"))
        print(discover_keys(engine, "orders"))
    finally:
        engine.dispose()
