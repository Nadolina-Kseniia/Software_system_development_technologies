"""idempotency keys

Revision ID: 0004
Revises: 0003
Create Date: 2026-12-01
"""

from alembic import op

# ID текущего файла
revision = "0004"

# ID предыдущего файла (пароли)
down_revision = "0003"


def upgrade() -> None:
    op.execute("""
        CREATE TABLE idempotency_keys (
            key          text        PRIMARY KEY,
            user_id      uuid        NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            request_hash text        NOT NULL,
            response     jsonb       NOT NULL,
            created_at   timestamptz NOT NULL DEFAULT now()
        )
    """)
    op.execute("CREATE INDEX idempotency_keys_created_idx ON idempotency_keys (created_at)")


def downgrade() -> None:
    op.execute("DROP TABLE idempotency_keys")
