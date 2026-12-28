"""ocr fields on check_attachments

Revision ID: 2f8a1c3d9e01
Revises: b14eea9f0101
Create Date: 2026-12-03 15:40:00
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "2f8a1c3d9e01"
down_revision: Union[str, None] = "b14eea9f0101"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "check_attachments",
        sa.Column("ocr_status", sa.String(length=16), nullable=False, server_default="pending"),
    )
    op.add_column("check_attachments", sa.Column("ocr_text", sa.Text(), nullable=True))
    op.add_column("check_attachments", sa.Column("invoice_no", sa.String(length=32), nullable=True))
    op.add_column("check_attachments", sa.Column("invoice_date", sa.Date(), nullable=True))
    op.add_column(
        "check_attachments", sa.Column("invoice_amount_cents", sa.Integer(), nullable=True)
    )
    op.add_column("check_attachments", sa.Column("buyer_name", sa.String(length=200), nullable=True))
    op.add_column("check_attachments", sa.Column("seller_name", sa.String(length=200), nullable=True))
    op.create_index(
        "ix_check_attachments_invoice_no", "check_attachments", ["invoice_no"], unique=False
    )


def downgrade() -> None:
    op.drop_index("ix_check_attachments_invoice_no", table_name="check_attachments")
    op.drop_column("check_attachments", "seller_name")
    op.drop_column("check_attachments", "buyer_name")
    op.drop_column("check_attachments", "invoice_amount_cents")
    op.drop_column("check_attachments", "invoice_date")
    op.drop_column("check_attachments", "invoice_no")
    op.drop_column("check_attachments", "ocr_text")
    op.drop_column("check_attachments", "ocr_status")
