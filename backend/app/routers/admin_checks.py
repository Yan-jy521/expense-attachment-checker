from collections import Counter
from datetime import datetime, timedelta, timezone
import mimetypes
from pathlib import Path
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.config import settings
from app.db import get_db
from app.deps import get_current_user
from app.models import AttachmentRule, Check, CheckAttachment, ExpenseType, User, utcnow
from app.routers.checks import compute_check

router = APIRouter(prefix="/api/admin", tags=["admin-checks"])


class ReviewIn(BaseModel):
    review_status: str
    reason: str = ""


def _check_dict(c: Check, attachment_count: int = 0) -> dict:
    return {
        "id": c.id,
        "employee_name": c.employee_name,
        "dept": c.dept,
        "amount_cents": c.amount_cents,
        "status": c.status,
        "review_status": c.review_status,
        "ticket_no": c.ticket_no,
        "attachment_count": attachment_count,
        "created_at": c.created_at.isoformat() if c.created_at else None,
    }


@router.get("/checks")
def list_checks(
    date: str | None = None,
    status: str | None = None,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(Check).filter_by(company_id=user.company_id)
    if status:
        q = q.filter(Check.status == status)
    if date:
        try:
            day = datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            raise HTTPException(status_code=422, detail="日期格式应为 YYYY-MM-DD")
        tz = ZoneInfo(settings.timezone)
        start = day.replace(tzinfo=tz).astimezone(timezone.utc).replace(tzinfo=None)
        end = (day.replace(tzinfo=tz) + timedelta(days=1)).astimezone(
            timezone.utc
        ).replace(tzinfo=None)
        q = q.filter(Check.created_at >= start, Check.created_at < end)
    checks = q.order_by(Check.created_at.desc()).all()
    counts = {
        check_id: total
        for check_id, total in db.query(
            CheckAttachment.check_id, func.count(CheckAttachment.id)
        )
        .filter(CheckAttachment.check_id.in_([c.id for c in checks]))
        .group_by(CheckAttachment.check_id)
        .all()
    }
    return [_check_dict(c, counts.get(c.id, 0)) for c in checks]


def _get_company_check(check_id: int, user: User, db: Session) -> Check:
    check = db.get(Check, check_id)
    if check is None or check.company_id != user.company_id:
        raise HTTPException(status_code=404, detail="单据不存在")
    return check


@router.get("/checks/{check_id}/attachments")
def list_attachments(
    check_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    check = _get_company_check(check_id, user, db)
    names = {
        key: name
        for key, name in db.query(AttachmentRule.attach_key, AttachmentRule.attach_name)
        .join(ExpenseType, ExpenseType.id == AttachmentRule.expense_type_id)
        .filter(ExpenseType.company_id == user.company_id)
        .all()
    }
    rows = (
        db.query(CheckAttachment)
        .filter(CheckAttachment.check_id == check.id)
        .order_by(CheckAttachment.id)
        .all()
    )
    return [
        {
            "id": a.id,
            "attach_key": a.attach_key,
            "attach_name": names.get(a.attach_key, a.attach_key),
            "thumb_url": f"/api/admin/checks/{check.id}/attachments/{a.id}/thumb",
            "file_url": f"/api/admin/checks/{check.id}/attachments/{a.id}/file",
            "invoice_no": a.invoice_no,
            "invoice_date": a.invoice_date.isoformat() if a.invoice_date else None,
            "invoice_amount_cents": a.invoice_amount_cents,
            "buyer_name": a.buyer_name,
            "seller_name": a.seller_name,
        }
        for a in rows
    ]


def _attachment(check_id: int, attachment_id: int, user: User, db: Session) -> CheckAttachment:
    check = _get_company_check(check_id, user, db)
    row = db.get(CheckAttachment, attachment_id)
    if row is None or row.check_id != check.id:
        raise HTTPException(status_code=404, detail="附件不存在")
    return row


@router.get("/checks/{check_id}/attachments/{attachment_id}/thumb")
def attachment_thumb(
    check_id: int,
    attachment_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = _attachment(check_id, attachment_id, user, db)
    if not row.thumb_path or not Path(row.thumb_path).is_file():
        raise HTTPException(status_code=404, detail="缩略图不存在")
    return FileResponse(row.thumb_path)


@router.get("/checks/{check_id}/attachments/{attachment_id}/file")
def attachment_file(
    check_id: int,
    attachment_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = _attachment(check_id, attachment_id, user, db)
    if not row.file_path or not Path(row.file_path).is_file():
        raise HTTPException(status_code=404, detail="附件不存在")
    media_type = mimetypes.guess_type(row.file_path)[0] or "application/octet-stream"
    return FileResponse(
        row.file_path, media_type=media_type, content_disposition_type="inline"
    )


@router.post("/checks/{check_id}/review")
def review_check(
    check_id: int,
    payload: ReviewIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.review_status not in {"approved", "returned"}:
        raise HTTPException(status_code=422, detail="review_status 只能是 approved 或 returned")
    check = db.get(Check, check_id)
    if check is None or check.company_id != user.company_id:
        raise HTTPException(status_code=404, detail="单据不存在")
    check.review_status = payload.review_status
    check.reviewed_at = utcnow()
    db.commit()
    return {"ok": True, "review_status": check.review_status}


@router.get("/stats")
def stats(
    days: int = 7,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    since = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(
        days=max(1, min(days, 90))
    )
    rows = (
        db.query(Check)
        .filter(Check.company_id == user.company_id, Check.created_at >= since)
        .all()
    )
    counter: Counter[str] = Counter()
    for c in rows:
        state = compute_check(db, c)
        for m in state["missing"]:
            counter[m["attach_key"]] += 1
    names = {
        key: name
        for key, name in db.query(AttachmentRule.attach_key, AttachmentRule.attach_name)
        .join(ExpenseType, ExpenseType.id == AttachmentRule.expense_type_id)
        .filter(ExpenseType.company_id == user.company_id)
        .all()
    }
    reviewed = [c for c in rows if c.review_status in {"approved", "returned"}]

    def bucket(items: list[Check]) -> dict:
        total = len(items)
        returned = sum(1 for c in items if c.review_status == "returned")
        return {
            "total": total,
            "returned": returned,
            "rate": round(returned / total, 4) if total else 0.0,
        }

    return {
        "checks": len(rows),
        "passed": sum(1 for c in rows if c.status == "passed"),
        "returned": sum(1 for c in rows if c.review_status == "returned"),
        "ticket_compare": {
            "with_ticket": bucket([c for c in reviewed if c.ticket_no]),
            "without_ticket": bucket([c for c in reviewed if not c.ticket_no]),
        },
        "top_missing": [
            {"attach_key": k, "attach_name": names.get(k, k), "count": v}
            for k, v in counter.most_common(3)
        ],
    }
