"""create knowledge document chunks

Revision ID: 40987960fe42
Revises: 92a5b83ab584
Create Date: 2026-12-28 21:42:40.614563

"""

from collections.abc import Sequence

from alembic import op

revision: str = "40987960fe42"
down_revision: str | Sequence[str] | None = "92a5b83ab584"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Create the LangChain-compatible chunk table."""
    op.execute("""
        CREATE TABLE knowledge.document_chunks (
            langchain_id UUID PRIMARY KEY,
            content TEXT NOT NULL,
            embedding VECTOR(768) NOT NULL,
            langchain_metadata JSON
        )
    """)


def downgrade() -> None:
    """Remove the chunk table."""
    op.drop_table("document_chunks", schema="knowledge")
