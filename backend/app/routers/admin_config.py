from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import get_current_user
from app.models import AttachmentRule, Company, ExpenseType, User
from app.schemas import ExpenseTypeIn, RuleIn, SettingsIn
from app.services.net import lan_ip

router = APIRouter(prefix="/api/admin", tags=["admin"])

ALLOWED_DEPENDS = {"none", "nights", "people", "days"}

DEFAULT_SETTINGS = {
    "hotel_limit_cents": 48000,
    "meal_limit_cents": 5000,
    "entertainment_limit_cents": 20000,
    "days_check_enabled": True,
}


def _rule_dict(r: AttachmentRule) -> dict:
    return {
        "id": r.id,
        "attach_key": r.attach_key,
        "attach_name": r.attach_name,
        "min_count": r.min_count,
        "allow_later": r.allow_later,
        "require_upload": r.require_upload,
        "depends_on": r.depends_on,
        "condition_json": r.condition_json,
    }


def _type_dict(db: Session, et: ExpenseType) -> dict:
    rules = (
        db.query(AttachmentRule)
        .filter_by(expense_type_id=et.id)
        .order_by(AttachmentRule.id)
        .all()
    )
    return {
        "id": et.id,
        "code": et.code,
        "name": et.name,
        "category": et.category,
        "description": et.description,
        "enabled": et.enabled,
        "rules": [_rule_dict(r) for r in rules],
    }


def _get_type(db: Session, user: User, type_id: int) -> ExpenseType:
    et = db.get(ExpenseType, type_id)
    if et is None or et.company_id != user.company_id:
        raise HTTPException(status_code=404, detail="费用类型不存在")
    return et


@router.get("/expense-types")
def list_expense_types(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = (
        db.query(ExpenseType)
        .filter_by(company_id=user.company_id)
        .order_by(ExpenseType.id)
        .all()
    )
    return [_type_dict(db, et) for et in rows]


@router.post("/expense-types")
def create_expense_type(
    payload: ExpenseTypeIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    et = ExpenseType(
        company_id=user.company_id,
        code=payload.code,
        name=payload.name,
        category=payload.category,
        description=payload.description,
        enabled=payload.enabled,
    )
    db.add(et)
    db.commit()
    db.refresh(et)
    return _type_dict(db, et)


@router.put("/expense-types/{type_id}")
def update_expense_type(
    type_id: int,
    payload: ExpenseTypeIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    et = _get_type(db, user, type_id)
    et.code = payload.code
    et.name = payload.name
    et.category = payload.category
    et.description = payload.description
    et.enabled = payload.enabled
    db.commit()
    return _type_dict(db, et)


@router.delete("/expense-types/{type_id}")
def delete_expense_type(
    type_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    et = _get_type(db, user, type_id)
    db.query(AttachmentRule).filter_by(expense_type_id=et.id).delete()
    db.delete(et)
    db.commit()
    return {"ok": True}


@router.get("/expense-types/{type_id}/rules")
def get_rules(
    type_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    et = _get_type(db, user, type_id)
    rules = (
        db.query(AttachmentRule)
        .filter_by(expense_type_id=et.id)
        .order_by(AttachmentRule.id)
        .all()
    )
    return [_rule_dict(r) for r in rules]


@router.put("/expense-types/{type_id}/rules")
def put_rules(
    type_id: int,
    rules: list[RuleIn],
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    et = _get_type(db, user, type_id)
    for r in rules:
        if r.depends_on not in ALLOWED_DEPENDS:
            raise HTTPException(
                status_code=422, detail=f"depends_on 只能取 {sorted(ALLOWED_DEPENDS)}"
            )
    db.query(AttachmentRule).filter_by(expense_type_id=et.id).delete()
    for r in rules:
        db.add(
            AttachmentRule(
                expense_type_id=et.id,
                attach_key=r.attach_key,
                attach_name=r.attach_name,
                min_count=r.min_count,
                allow_later=r.allow_later,
                require_upload=r.require_upload,
                depends_on=r.depends_on,
            )
        )
    db.commit()
    return {
        "rules": [
            _rule_dict(r)
            for r in db.query(AttachmentRule)
            .filter_by(expense_type_id=et.id)
            .order_by(AttachmentRule.id)
            .all()
        ]
    }


@router.get("/settings")
def get_settings(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    company = db.get(Company, user.company_id)
    merged = {**DEFAULT_SETTINGS, **(company.settings or {})}
    return {**merged, "company_name": company.name}


@router.put("/settings")
def put_settings(
    payload: SettingsIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    company = db.get(Company, user.company_id)
    data = payload.model_dump(exclude_none=True)
    new_name = data.pop("name", None)
    if new_name is not None:
        trimmed = new_name.strip()
        if not trimmed:
            raise HTTPException(status_code=422, detail="公司名称不能为空")
        company.name = trimmed[:50]
    settings = dict(company.settings or {})
    for key, value in data.items():
        settings[key] = value
    company.settings = settings
    db.commit()
    return {**DEFAULT_SETTINGS, **settings, "company_name": company.name}


@router.get("/portal-link")
def portal_link(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    company = db.get(Company, user.company_id)
    path = f"/p/{company.portal_token}"
    ip = lan_ip()
    lan_url = f"http://{ip}:8000{path}" if ip else ""
    return {"url": path, "lan_url": lan_url}
