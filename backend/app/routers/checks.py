from dataclasses import asdict
import logging
import mimetypes
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.config import settings
from app.db import get_db
from app.models import AttachmentRule, Check, CheckAttachment, CheckItem, Company, ExpenseType
from app.routers.admin_config import DEFAULT_SETTINGS
from app.services.files import save_upload, validate_upload
from app.services.invoice_parse import normalize_company_name
from app.services.ocr import OcrUnavailable, recognize_invoice
from app.services.rules import EvalContext, RuleInput, evaluate, required_count
from app.services.standards import check_standards
from app.services.tickets import issue_ticket

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/checks", tags=["checks"])


class ItemIn(BaseModel):
    expense_type_id: int
    attach_key: str
    present_count: int = 0
    note: str | None = None
    exception_owner: str | None = None


class ItemsIn(BaseModel):
    items: list[ItemIn]


def get_check(db: Session, check_id: int, access: str | None = None) -> Check:
    """员工端单据接口的唯一入口：必须带上建单时下发的 access_token。"""
    check = db.get(Check, check_id)
    if check is None or not check.access_token or access != check.access_token:
        raise HTTPException(status_code=404, detail="单据不存在")
    return check


def _item_required(rule: AttachmentRule | None, check: Check) -> int:
    """按依赖条件算该项应有份数（住宿 2 晚→2 份住宿发票），无规则时按 1 份。"""
    if rule is None:
        return 1
    rules = [
        RuleInput(
            attach_key=rule.attach_key,
            attach_name=rule.attach_name,
            min_count=rule.min_count,
            allow_later=rule.allow_later,
            require_upload=rule.require_upload,
            depends_on=rule.depends_on,
        )
    ]
    ctx = EvalContext(
        trip_days=check.trip_days,
        hotel_nights=check.hotel_nights,
        people=check.people_count,
    )
    return required_count(rules[0], ctx)


@router.post("/{check_id}/items")
def save_items(
    check_id: int,
    payload: ItemsIn,
    access: str | None = Query(None),
    db: Session = Depends(get_db),
):
    check = get_check(db, check_id, access)
    for item in payload.items:
        et = db.get(ExpenseType, item.expense_type_id)
        if et is None or et.company_id != check.company_id:
            raise HTTPException(status_code=404, detail="费用类型不存在")
        row = (
            db.query(CheckItem)
            .filter_by(
                check_id=check.id,
                expense_type_id=item.expense_type_id,
                attach_key=item.attach_key,
            )
            .first()
        )
        if row is None:
            row = CheckItem(
                check_id=check.id,
                expense_type_id=item.expense_type_id,
                attach_key=item.attach_key,
            )
            db.add(row)
        row.present_count = max(0, item.present_count)
        row.note = item.note
        row.exception_owner = item.exception_owner
    db.commit()
    return {"ok": True}


@router.get("/{check_id}")
def get_check_detail(
    check_id: int, access: str | None = Query(None), db: Session = Depends(get_db)
):
    check = get_check(db, check_id, access)
    rows = (
        db.query(CheckItem, ExpenseType, AttachmentRule)
        .join(ExpenseType, ExpenseType.id == CheckItem.expense_type_id)
        .outerjoin(
            AttachmentRule,
            (AttachmentRule.expense_type_id == CheckItem.expense_type_id)
            & (AttachmentRule.attach_key == CheckItem.attach_key),
        )
        .filter(CheckItem.check_id == check.id)
        .order_by(CheckItem.expense_type_id, CheckItem.id)
        .all()
    )
    attachments = db.query(CheckAttachment).filter_by(check_id=check.id).all()
    return {
        "id": check.id,
        "employee_name": check.employee_name,
        "dept": check.dept,
        "amount_cents": check.amount_cents,
        "note": check.note,
        "status": check.status,
        "ticket_no": check.ticket_no,
        "trip_days": check.trip_days,
        "hotel_nights": check.hotel_nights,
        "people": check.people_count,
        "items": [
            {
                "expense_type_id": item.expense_type_id,
                "expense_type_name": et.name,
                "attach_key": item.attach_key,
                "attach_name": rule.attach_name if rule else item.attach_key,
                "min_count": rule.min_count if rule else 1,
                "required": _item_required(rule, check),
                "allow_later": rule.allow_later if rule else False,
                "require_upload": rule.require_upload if rule else False,
                "depends_on": rule.depends_on if rule else "none",
                "present_count": item.present_count,
                "note": item.note,
                "exception_owner": item.exception_owner,
            }
            for item, et, rule in rows
        ],
        "attachments": [
            {
                "id": a.id,
                "attach_key": a.attach_key,
                "thumb_url": f"/api/checks/{check.id}/attachments/{a.id}/thumb?access={access}",
                "file_url": f"/api/checks/{check.id}/attachments/{a.id}/file?access={access}",
                "ocr_status": a.ocr_status,
                "invoice_no": a.invoice_no,
                "invoice_date": a.invoice_date.isoformat() if a.invoice_date else None,
                "invoice_amount_cents": a.invoice_amount_cents,
                "buyer_name": a.buyer_name,
                "seller_name": a.seller_name,
            }
            for a in attachments
        ],
    }


def _file_response(path: str) -> FileResponse:
    if not path or not Path(path).is_file():
        raise HTTPException(status_code=404, detail="附件不存在")
    media_type = mimetypes.guess_type(path)[0] or "application/octet-stream"
    return FileResponse(path, media_type=media_type, content_disposition_type="inline")


@router.get("/{check_id}/attachments/{attachment_id}/thumb")
def get_thumb(
    check_id: int,
    attachment_id: int,
    access: str | None = Query(None),
    db: Session = Depends(get_db),
):
    get_check(db, check_id, access)
    row = db.get(CheckAttachment, attachment_id)
    if row is None or row.check_id != check_id or not row.thumb_path:
        raise HTTPException(status_code=404, detail="附件不存在")
    return FileResponse(row.thumb_path)


@router.get("/{check_id}/attachments/{attachment_id}/file")
def get_file(
    check_id: int,
    attachment_id: int,
    access: str | None = Query(None),
    db: Session = Depends(get_db),
):
    get_check(db, check_id, access)
    row = db.get(CheckAttachment, attachment_id)
    if row is None or row.check_id != check_id:
        raise HTTPException(status_code=404, detail="附件不存在")
    return _file_response(row.file_path)


def _rules_by_type(db: Session, check: Check) -> dict[int, list[RuleInput]]:
    type_ids = {
        i.expense_type_id
        for i in db.query(CheckItem).filter_by(check_id=check.id).all()
    }
    out: dict[int, list[RuleInput]] = {}
    for type_id in type_ids:
        rules = (
            db.query(AttachmentRule)
            .filter_by(expense_type_id=type_id)
            .order_by(AttachmentRule.id)
            .all()
        )
        out[type_id] = [
            RuleInput(
                attach_key=r.attach_key,
                attach_name=r.attach_name,
                min_count=r.min_count,
                allow_later=r.allow_later,
                require_upload=r.require_upload,
                depends_on=r.depends_on,
            )
            for r in rules
        ]
    return out


def compute_check(db: Session, check: Check) -> dict:
    """只计算不落库：供 /evaluate 与财务统计共用。"""
    items = db.query(CheckItem).filter_by(check_id=check.id).all()
    ctx = EvalContext(
        trip_days=check.trip_days,
        hotel_nights=check.hotel_nights,
        people=check.people_count,
    )
    gaps = []
    for type_id, rules in _rules_by_type(db, check).items():
        present = {
            i.attach_key: i.present_count for i in items if i.expense_type_id == type_id
        }
        gaps.extend(evaluate(rules, present, ctx))

    company = db.get(Company, check.company_id)
    limits = {**DEFAULT_SETTINGS, **(company.settings or {})}
    type_ids = {i.expense_type_id for i in items}
    codes = {
        et.code
        for et in db.query(ExpenseType).filter(ExpenseType.id.in_(type_ids)).all()
    } if type_ids else set()
    warnings = check_standards(
        trip_days=check.trip_days,
        hotel_nights=check.hotel_nights,
        hotel_total_cents=check.amount_cents,
        amount_cents=check.amount_cents,
        people=check.people_count,
        hotel_limit_cents=limits["hotel_limit_cents"],
        entertainment_limit_cents=limits["entertainment_limit_cents"],
        days_check_enabled=limits["days_check_enabled"],
        has_entertainment="entertainment" in codes,
    )
    missing = [asdict(g) for g in gaps if not g.allow_later]
    exceptions = [asdict(g) for g in gaps if g.allow_later]
    if missing:
        status = "draft"
    elif exceptions:
        status = "pending"
    else:
        status = "passed"
    invoice_warnings = _invoice_warnings(db, check, company)
    return {
        "company": company,
        "items": items,
        "missing": missing,
        "exceptions": exceptions,
        "warnings": [asdict(w) for w in warnings] + invoice_warnings,
        "status": status,
    }


def _invoice_warnings(db: Session, check: Check, company: Company) -> list[dict]:
    """发票层面的提示：抬头不符、票号重复、金额合计不一致。不阻断提交。"""
    rows = db.query(CheckAttachment).filter_by(check_id=check.id).all()
    out: list[dict] = []
    company_norm = normalize_company_name(company.name)
    total_cents = 0
    for row in rows:
        if row.buyer_name and normalize_company_name(row.buyer_name) != company_norm:
            out.append(
                {
                    "code": "invoice_buyer_mismatch",
                    "message": f"「{row.attach_key}」购买方名称与本单公司不一致：{row.buyer_name}",
                }
            )
        if row.invoice_no:
            others = (
                db.query(CheckAttachment)
                .join(Check, Check.id == CheckAttachment.check_id)
                .filter(
                    Check.company_id == company.id,
                    CheckAttachment.invoice_no == row.invoice_no,
                    CheckAttachment.check_id != check.id,
                )
                .count()
            )
            if others:
                out.append(
                    {
                        "code": "invoice_duplicate",
                        "message": f"发票号 {row.invoice_no} 已在其他单据中使用（{others} 处）",
                    }
                )
        if row.invoice_amount_cents:
            total_cents += row.invoice_amount_cents
    if total_cents and abs(total_cents - check.amount_cents) >= 100:
        out.append(
            {
                "code": "invoice_amount_mismatch",
                "message": (
                    f"发票金额合计 {total_cents / 100:.2f} 元，"
                    f"与单据金额 {check.amount_cents / 100:.2f} 元不一致"
                ),
            }
        )
    return out


def _snapshot_items(db: Session, check: Check) -> list[dict]:
    rows = (
        db.query(CheckItem, ExpenseType, AttachmentRule)
        .join(ExpenseType, ExpenseType.id == CheckItem.expense_type_id)
        .outerjoin(
            AttachmentRule,
            (AttachmentRule.expense_type_id == CheckItem.expense_type_id)
            & (AttachmentRule.attach_key == CheckItem.attach_key),
        )
        .filter(CheckItem.check_id == check.id)
        .order_by(CheckItem.expense_type_id, CheckItem.id)
        .all()
    )
    return [
        {
            "attach_key": item.attach_key,
            "attach_name": rule.attach_name if rule else item.attach_key,
            "expense_type_name": et.name,
            "present_count": item.present_count,
            "min_count": rule.min_count if rule else 1,
            "required": _item_required(rule, check),
        }
        for item, et, rule in rows
    ]


def _type_names(db: Session, check: Check) -> str:
    ids = {i.expense_type_id for i in db.query(CheckItem).filter_by(check_id=check.id).all()}
    if not ids:
        return ""
    names = [
        et.name for et in db.query(ExpenseType).filter(ExpenseType.id.in_(ids)).order_by(ExpenseType.id).all()
    ]
    return "、".join(names)


@router.post("/{check_id}/evaluate")
def evaluate_check(
    check_id: int, access: str | None = Query(None), db: Session = Depends(get_db)
):
    check = get_check(db, check_id, access)
    state = compute_check(db, check)
    check.status = state["status"]
    payload = {
        "missing": state["missing"],
        "warnings": state["warnings"],
        "exceptions": state["exceptions"],
        "status": state["status"],
    }
    if state["status"] == "passed":
        issue_ticket(
            db,
            check,
            {
                "company": state["company"].name,
                "employee": check.employee_name,
                "dept": check.dept,
                "amount_cents": check.amount_cents,
                "note": check.note,
                "expense_type_name": _type_names(db, check),
                "items": _snapshot_items(db, check),
                "warnings": state["warnings"],
                "exceptions": state["exceptions"],
            },
        )
        payload["ticket_no"] = check.ticket_no
    else:
        db.commit()
    return payload


@router.post("/{check_id}/attachments")
async def upload_attachment(
    check_id: int,
    attach_key: str = Form(...),
    file: UploadFile = File(...),
    access: str | None = Query(None),
    db: Session = Depends(get_db),
):
    check = get_check(db, check_id, access)
    data = await file.read()
    try:
        validate_upload(file.filename or "", file.content_type or "", len(data))
        stored, thumb = save_upload(data, file.filename or "a.png", settings.upload_dir)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    row = CheckAttachment(
        check_id=check.id,
        attach_key=attach_key,
        file_path=stored,
        thumb_path=thumb,
    )
    fields = None
    try:
        fields, raw_text = recognize_invoice(stored)
    except OcrUnavailable as exc:
        logger.warning("OCR 不可用，跳过识别：%s", exc)
        row.ocr_status = "skipped"
    except Exception:  # noqa: BLE001 - 识别失败不能影响上传
        logger.exception("OCR 识别失败：%s", stored)
        row.ocr_status = "failed"
    else:
        if fields.is_empty():
            row.ocr_status = "failed"
        else:
            row.ocr_status = "ok"
            row.invoice_no = fields.invoice_no or None
            row.invoice_date = fields.invoice_date
            row.invoice_amount_cents = fields.amount_cents
            row.buyer_name = fields.buyer_name or None
            row.seller_name = fields.seller_name or None
        row.ocr_text = raw_text[:4000]
    db.add(row)
    db.commit()
    return {
        "id": row.id,
        "thumb_url": f"/api/checks/{check.id}/attachments/{row.id}/thumb?access={access}",
        "file_url": f"/api/checks/{check.id}/attachments/{row.id}/file?access={access}",
        "ocr_status": row.ocr_status,
        "invoice_no": row.invoice_no,
        "invoice_date": row.invoice_date.isoformat() if row.invoice_date else None,
        "invoice_amount_cents": row.invoice_amount_cents,
        "buyer_name": row.buyer_name,
        "seller_name": row.seller_name,
    }


@router.post("/{check_id}/issue")
def issue(
    check_id: int, access: str | None = Query(None), db: Session = Depends(get_db)
):
    check = get_check(db, check_id, access)
    if check.ticket_no:
        return {"ticket_no": check.ticket_no, "ticket_at": check.ticket_snapshot.get("created_at")}
    snapshot = check.ticket_snapshot or {
        "company": db.get(Company, check.company_id).name,
        "employee": check.employee_name,
        "dept": check.dept,
        "amount_cents": check.amount_cents,
        "note": check.note,
        "expense_type_name": _type_names(db, check),
        "items": _snapshot_items(db, check),
        "warnings": [],
        "exceptions": [],
    }
    issue_ticket(db, check, snapshot)
    return {"ticket_no": check.ticket_no, "ticket_at": check.ticket_snapshot.get("created_at")}
