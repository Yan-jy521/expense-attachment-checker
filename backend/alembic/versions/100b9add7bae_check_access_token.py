"""check access token

Revision ID: 100b9add7bae
Revises: 7b53b15811c2
Create Date: 2026-12-03 11:40:31.834764

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '100b9add7bae'
down_revision: Union[str, Sequence[str], None] = '7b53b15811c2'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column("checks", sa.Column("access_token", sa.String(length=32), nullable=True))
    op.execute("UPDATE checks SET access_token = REPLACE(UUID(), '-', '')")
    op.alter_column(
        "checks", "access_token", existing_type=sa.String(length=32), nullable=False
    )
    op.create_unique_constraint("uq_checks_access_token", "checks", ["access_token"])


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint("uq_checks_access_token", "checks", type_="unique")
    op.drop_column("checks", "access_token")
