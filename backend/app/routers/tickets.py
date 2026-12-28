from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Check

router = APIRouter(prefix="/api/tickets", tags=["tickets"])


@router.get("/{ticket_no}")
def verify_ticket(ticket_no: str, db: Session = Depends(get_db)):
    check = db.query(Check).filter_by(ticket_no=ticket_no).first()
    if check is None or not check.ticket_snapshot:
        raise HTTPException(status_code=404, detail="凭条不存在")
    return check.ticket_snapshot
