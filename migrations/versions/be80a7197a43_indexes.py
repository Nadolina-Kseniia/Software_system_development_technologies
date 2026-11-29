
"""indexes

Revision ID: 0002
Revises: 0001
Create Date: 2026-11-22
"""

from alembic import op

revision = "0002"
down_revision = "0001"


def upgrade() -> None:
    # "My bookings, newest first" — requirement FR-03
    op.execute("""
        CREATE INDEX bookings_user_recent_idx
            ON bookings (user_id, starts_at DESC)
    """)

    # "Bookings on a date" for the seat list — requirement FR-01.
    # Partial: cancelled bookings are not needed in this query.
    op.execute("""
        CREATE INDEX bookings_active_start_idx
            ON bookings (starts_at)
            WHERE status = 'active'
    """)

    # The overlap search index is created by bookings_no_overlap itself
    # (EXCLUDE USING gist). A separate (seat_id, starts_at) index was tried
    # in the first draft and removed after the query plan showed it is
    # not used (step 10).


def downgrade() -> None:
    op.execute("DROP INDEX bookings_active_start_idx")
    op.execute("DROP INDEX bookings_user_recent_idx")
