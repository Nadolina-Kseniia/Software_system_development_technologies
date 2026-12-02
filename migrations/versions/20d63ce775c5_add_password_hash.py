"""add password hash

Revision ID: 0003
Revises: 0002
Create Date: 2026-12-01
"""

from alembic import op

# ID текущего файла (идет третьим по счету)
revision = "0003"

# ID предыдущего файла (тот, где indexes)
down_revision = "0002"


def upgrade() -> None:
    op.execute("ALTER TABLE users ADD COLUMN password_hash text")


def downgrade() -> None:
    op.execute("ALTER TABLE users DROP COLUMN password_hash")
