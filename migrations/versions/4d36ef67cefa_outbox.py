"""outbox

Revision ID: 0008
Revises: 0007
Create Date: 2026-12-10
"""

from alembic import op

revision = "0008"
down_revision = "0004"


def upgrade() -> None:
    op.execute("""
        CREATE TABLE outbox (
            id          uuid        PRIMARY KEY,
            event_type  text        NOT NULL,
            payload     jsonb       NOT NULL,
            created_at  timestamptz NOT NULL DEFAULT now(),
            processed_at timestamptz
        )
    """)
    op.execute(
        "CREATE INDEX outbox_unprocessed_idx ON outbox (created_at) WHERE processed_at IS NULL"
    )


def downgrade() -> None:
    op.execute("DROP TABLE outbox")
