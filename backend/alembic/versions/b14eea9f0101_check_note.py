"""check note

Revision ID: b14eea9f0101
Revises: 100b9add7bae
Create Date: 2026-12-03 11:49:12.797296

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b14eea9f0101'
down_revision: Union[str, Sequence[str], None] = '100b9add7bae'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        "checks", sa.Column("note", sa.String(length=200), nullable=False, server_default="")
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("checks", "note")
