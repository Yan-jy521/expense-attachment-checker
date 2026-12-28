from datetime import date, datetime, timezone
from typing import Any
from uuid import uuid4

from sqlalchemy import (
    JSON,
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Company(Base):
    __tablename__ = "companies"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), default="")
    slug: Mapped[str] = mapped_column(String(50), unique=True)
    portal_token: Mapped[str] = mapped_column(String(64), unique=True)
    settings: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id"))
    username: Mapped[str] = mapped_column(String(50), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)


class ExpenseType(Base):
    __tablename__ = "expense_types"
    __table_args__ = (
        UniqueConstraint("company_id", "code", name="uq_expense_type_code"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id"))
    code: Mapped[str] = mapped_column(String(30))
    name: Mapped[str] = mapped_column(String(50))
    category: Mapped[str] = mapped_column(String(50), default="")
    description: Mapped[str] = mapped_column(Text, default="")
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)


class AttachmentRule(Base):
    __tablename__ = "attachment_rules"
    __table_args__ = (
        UniqueConstraint("expense_type_id", "attach_key", name="uq_rule_key"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    expense_type_id: Mapped[int] = mapped_column(
        ForeignKey("expense_types.id", ondelete="CASCADE")
    )
    attach_key: Mapped[str] = mapped_column(String(50))
    attach_name: Mapped[str] = mapped_column(String(50))
    min_count: Mapped[int] = mapped_column(Integer, default=0)
    allow_later: Mapped[bool] = mapped_column(Boolean, default=False)
    require_upload: Mapped[bool] = mapped_column(Boolean, default=False)
    depends_on: Mapped[str] = mapped_column(String(20), default="none")
    condition_json: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)


class Check(Base):
    __tablename__ = "checks"

    id: Mapped[int] = mapped_column(primary_key=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id"))
    employee_name: Mapped[str] = mapped_column(String(50))
    dept: Mapped[str] = mapped_column(String(50), default="")
    scene: Mapped[str] = mapped_column(String(20), default="individual")
    invoice_type: Mapped[str] = mapped_column(String(20), default="digital")
    amount_cents: Mapped[int] = mapped_column(Integer, default=0)
    trip_days: Mapped[int] = mapped_column(Integer, default=0)
    hotel_nights: Mapped[int] = mapped_column(Integer, default=0)
    people_count: Mapped[int] = mapped_column(Integer, default=1)
    status: Mapped[str] = mapped_column(String(20), default="draft")
    review_status: Mapped[str] = mapped_column(String(20), default="none")
    ticket_no: Mapped[str | None] = mapped_column(String(20), unique=True, nullable=True)
    note: Mapped[str] = mapped_column(String(200), default="")
    ticket_snapshot: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    access_token: Mapped[str] = mapped_column(
        String(32), unique=True, default=lambda: uuid4().hex
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, index=True)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class CheckItem(Base):
    __tablename__ = "check_items"
    __table_args__ = (
        UniqueConstraint(
            "check_id", "expense_type_id", "attach_key", name="uq_check_item"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    check_id: Mapped[int] = mapped_column(
        ForeignKey("checks.id", ondelete="CASCADE")
    )
    expense_type_id: Mapped[int] = mapped_column(ForeignKey("expense_types.id"))
    attach_key: Mapped[str] = mapped_column(String(50))
    present_count: Mapped[int] = mapped_column(Integer, default=0)
    note: Mapped[str | None] = mapped_column(String(255), nullable=True)
    exception_owner: Mapped[str | None] = mapped_column(String(50), nullable=True)


class CheckAttachment(Base):
    __tablename__ = "check_attachments"

    id: Mapped[int] = mapped_column(primary_key=True)
    check_id: Mapped[int] = mapped_column(
        ForeignKey("checks.id", ondelete="CASCADE")
    )
    attach_key: Mapped[str] = mapped_column(String(50))
    file_path: Mapped[str] = mapped_column(String(255))
    thumb_path: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

    # OCR / 发票识别结果
    ocr_status: Mapped[str] = mapped_column(String(16), default="pending")
    ocr_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    invoice_no: Mapped[str | None] = mapped_column(String(32), nullable=True, index=True)
    invoice_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    invoice_amount_cents: Mapped[int | None] = mapped_column(Integer, nullable=True)
    buyer_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    seller_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
