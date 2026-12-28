from sqlalchemy import URL, create_engine, text
from sqlalchemy.engine import Engine

from app.core.config import AnalyticsDatabaseSettings, DatabaseSettings


def create_analytics_engine() -> Engine:
    return create_database_engine(AnalyticsDatabaseSettings())


def create_database_url(settings: DatabaseSettings) -> URL:
    """Build a PostgreSQL connection URL from validated settings."""
    return URL.create(
        drivername="postgresql+psycopg",
        username=settings.postgres_user,
        password=settings.postgres_password.get_secret_value(),
        host=settings.postgres_host,
        port=settings.postgres_port,
        database=settings.postgres_db,
    )


def create_database_engine(settings: DatabaseSettings) -> Engine:
    """Create a connection pool without opening a connection immediately."""
    return create_engine(create_database_url(settings), pool_pre_ping=True)


def check_connection(engine: Engine) -> None:
    with engine.connect() as connection:
        connection.execute(text("SELECT 1")).scalar_one()


def main() -> None:
    # engine = create_database_engine(DatabaseSettings())
    engine = create_database_engine(AnalyticsDatabaseSettings())
    try:
        check_connection(engine)
        print("PostgreSQL connection verified.")
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
