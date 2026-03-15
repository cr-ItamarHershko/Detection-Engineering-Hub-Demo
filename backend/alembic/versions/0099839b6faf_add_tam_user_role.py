"""add_tam_user_role

Revision ID: 0099839b6faf
Revises: 8b8d5377e2d3
Create Date: 2026-03-15 12:43:04.657367

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '0099839b6faf'
down_revision: Union[str, None] = '8b8d5377e2d3'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    conn = op.get_bind()
    if conn.dialect.name == "postgresql":
        op.execute("ALTER TYPE userrole ADD VALUE IF NOT EXISTS 'tam'")


def downgrade() -> None:
    pass
