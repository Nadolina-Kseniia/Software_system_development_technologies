"""audit_log

Revision ID: 0009
Revises: 0008
Create Date: 2026-12-10
"""

from alembic import op

revision = "0009"
down_revision = "0008"


def upgrade() -> None:
    op.execute("""
        CREATE TABLE audit_log (
            id          uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
            user_id     uuid        NOT NULL,
            action      text        NOT NULL,
            entity_id   uuid,
            details     jsonb,
            created_at  timestamptz NOT NULL DEFAULT now()
        )
    """)
    op.execute("CREATE INDEX audit_log_user_idx ON audit_log (user_id, created_at DESC)")
    op.execute("CREATE INDEX audit_log_entity_idx ON audit_log (entity_id)")


def downgrade() -> None:
    op.execute("DROP TABLE audit_log")
