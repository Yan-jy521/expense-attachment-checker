from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import AttachmentRule, Check, CheckItem, Company, ExpenseType
from app.schemas import CheckCreateIn

router = APIRouter(prefix="/api/portal", tags=["portal"])


def get_company_by_token(db: Session, token: str) -> Company:
    company = db.query(Company).filter_by(portal_token=token).first()
    if company is None:
        raise HTTPException(status_code=404, detail="链接无效")
    return company


@router.get("/{token}")
def portal_home(token: str, db: Session = Depends(get_db)):
    company = get_company_by_token(db, token)
    types = (
        db.query(ExpenseType)
        .filter_by(company_id=company.id, enabled=True)
        .order_by(ExpenseType.id)
        .all()
    )
    return {
        "company_name": company.name,
        "expense_types": [
            {"id": t.id, "code": t.code, "name": t.name, "description": t.description}
            for t in types
        ],
    }


@router.post("/{token}/checks")
def create_check(token: str, payload: CheckCreateIn, db: Session = Depends(get_db)):
    company = get_company_by_token(db, token)
    types = (
        db.query(ExpenseType)
        .filter(
            ExpenseType.company_id == company.id,
            ExpenseType.enabled.is_(True),
            ExpenseType.code.in_(payload.expense_type_codes),
        )
        .all()
    )
    if {t.code for t in types} != set(payload.expense_type_codes):
        raise HTTPException(status_code=404, detail="费用类型不存在或已停用")

    check = Check(
        company_id=company.id,
        employee_name=payload.employee_name,
        dept=payload.dept,
        scene=payload.scene,
        invoice_type=payload.invoice_type,
        amount_cents=max(0, payload.amount_cents),
        trip_days=max(0, payload.trip_days),
        hotel_nights=max(0, payload.hotel_nights),
        people_count=max(1, payload.people),
        note=(payload.note or "").strip()[:200],
        status="draft",
        review_status="none",
    )
    db.add(check)
    db.flush()

    for et in types:
        rules = (
            db.query(AttachmentRule)
            .filter_by(expense_type_id=et.id)
            .order_by(AttachmentRule.id)
            .all()
        )
        for r in rules:
            db.add(
                CheckItem(
                    check_id=check.id,
                    expense_type_id=et.id,
                    attach_key=r.attach_key,
                    present_count=0,
                )
            )
    db.commit()
    return {"check_id": check.id, "access_token": check.access_token}
