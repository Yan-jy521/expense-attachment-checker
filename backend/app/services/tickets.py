import hashlib
import secrets
from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Check

ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def new_ticket_no() -> str:
    return "T-" + "".join(secrets.choice(ALPHABET) for _ in range(6))


def verify_code(ticket_no: str, company_id: int) -> str:
    """票面校验码：票号 + 公司 id 的短哈希，肉眼可核对、离线可复算。"""
    return hashlib.sha256(f"{ticket_no}:{company_id}".encode()).hexdigest()[:6].upper()


def issue_ticket(db: Session, check: Check, snapshot: dict) -> Check:
    """幂等出票：已有票号直接返回；写入冲突（并发）重试至多 3 次。"""
    if check.ticket_no:
        return check
    for _ in range(3):
        no = new_ticket_no()
        check.ticket_no = no
        check.ticket_snapshot = {
            **snapshot,
            "ticket_no": no,
            "verify_code": verify_code(no, check.company_id),
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        try:
            db.commit()
            return check
        except IntegrityError:
            db.rollback()
            db.refresh(check)
    raise HTTPException(status_code=500, detail="凭条号生成失败，请重试")
