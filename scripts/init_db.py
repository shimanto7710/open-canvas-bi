import argparse

from psycopg import sql
from sqlalchemy import text
from sqlalchemy.engine import Connection

from app.core.config import (
    AnalyticsDatabaseSettings,
    ApplicationDatabaseSettings,
    DatabaseSettings,
    MigrationDatabaseSettings,
)
from app.database.connection import create_database_engine

BUSINESS_TABLES = [
    "categories",
    "customers",
    "products",
    "sellers",
    "orders",
    "order_items",
    "order_payments",
    "order_reviews",
]


def ensure_role(connection: Connection, settings: DatabaseSettings):
    exists = connection.execute(
        text("SELECT 1 FROM pg_roles WHERE rolname = :name"),
        {"name": settings.postgres_user},
    ).scalar()

    if not exists:
        with connection.connection.driver_connection.cursor() as cursor:
            cursor.execute(
                sql.SQL("CREATE ROLE {} WITH LOGIN PASSWORD {}").format(
                    sql.Identifier(settings.postgres_user),
                    sql.Literal(settings.postgres_password.get_secret_value()),
                )
            )


def grant_database_access(
    connection: Connection,
    admin: DatabaseSettings,
    roles: list[DatabaseSettings],
):
    with connection.connection.driver_connection.cursor() as cursor:
        for role in roles:
            cursor.execute(
                sql.SQL("GRANT CONNECT ON DATABASE {} TO {}").format(
                    sql.Identifier(admin.postgres_db),
                    sql.Identifier(role.postgres_user),
                )
            )


def grant_initial_permissions(
    connection: Connection,
    migration: MigrationDatabaseSettings,
    analytics: AnalyticsDatabaseSettings,
):
    with connection.connection.driver_connection.cursor() as cursor:
        cursor.execute(
            sql.SQL("GRANT USAGE, CREATE ON SCHEMA public TO {}").format(
                sql.Identifier(migration.postgres_user)
            )
        )

        cursor.execute(
            sql.SQL("GRANT USAGE ON SCHEMA public TO {}").format(
                sql.Identifier(analytics.postgres_user)
            )
        )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--grant-business-access", action="store_true")
    parser.add_argument("--grant-knowledge-access", action="store_true")
    args = parser.parse_args()

    admin = DatabaseSettings()
    analytics = AnalyticsDatabaseSettings()
    migration = MigrationDatabaseSettings()
    application = ApplicationDatabaseSettings()

    roles = [analytics, migration, application]

    usernames = [admin.postgres_user] + [role.postgres_user for role in roles]

    if len(set(usernames)) != len(usernames):
        raise ValueError("Database roles must have distinct usernames.")

    engine = create_database_engine(admin)

    try:
        with engine.begin() as connection:
            for role in roles:
                ensure_role(connection, role)

            grant_database_access(connection, admin, roles)

            grant_initial_permissions(connection, migration, analytics)

            if args.grant_business_access:
                grant_business_access(connection, analytics)

            initialize_knowledge_schema(connection, migration, application)

            if args.grant_knowledge_access:
                grant_knowledge_access(connection, application)

        print("Database initialization successful.")

    finally:
        engine.dispose()


def grant_knowledge_access(
    connection: Connection,
    application: ApplicationDatabaseSettings,
):
    with connection.connection.driver_connection.cursor() as cursor:
        cursor.execute(
            sql.SQL(
                "GRANT SELECT, INSERT, UPDATE ON TABLE knowledge.document_chunks TO {}"
            ).format(sql.Identifier(application.postgres_user))
        )


def initialize_knowledge_schema(
    connection: Connection,
    migration: MigrationDatabaseSettings,
    application: ApplicationDatabaseSettings,
):
    with connection.connection.driver_connection.cursor() as cursor:
        cursor.execute("CREATE EXTENSION IF NOT EXISTS vector WITH SCHEMA public")

        cursor.execute(
            sql.SQL("CREATE SCHEMA IF NOT EXISTS knowledge AUTHORIZATION {}").format(
                sql.Identifier(migration.postgres_user)
            )
        )

        cursor.execute(
            sql.SQL("GRANT USAGE ON SCHEMA knowledge TO {}").format(
                sql.Identifier(application.postgres_user)
            )
        )


def grant_business_access(
    connection: Connection,
    analytics: AnalyticsDatabaseSettings,
):
    with connection.connection.driver_connection.cursor() as cursor:
        for table in BUSINESS_TABLES:
            cursor.execute(
                sql.SQL("GRANT SELECT ON TABLE public.{} TO {}").format(
                    sql.Identifier(table),
                    sql.Identifier(analytics.postgres_user),
                )
            )


if __name__ == "__main__":
    main()
