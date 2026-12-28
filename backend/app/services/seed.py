from sqlalchemy.orm import Session

from app.models import AttachmentRule, ExpenseType

TEMPLATES = [
    {
        "code": "travel",
        "name": "差旅",
        "category": "差旅",
        "description": "出差审批单、行程单、住宿发票与水单、机票/车票",
        "rules": [
            {"attach_key": "travel_approval", "attach_name": "出差审批单", "require_upload": True},
            {"attach_key": "itinerary", "attach_name": "行程单"},
            {"attach_key": "hotel_invoice", "attach_name": "住宿发票", "depends_on": "nights", "require_upload": True},
            {"attach_key": "hotel_receipt", "attach_name": "住宿水单", "depends_on": "nights"},
            {"attach_key": "transport_ticket", "attach_name": "机票/车票", "require_upload": True},
        ],
    },
    {
        "code": "traffic",
        "name": "交通",
        "category": "交通",
        "description": "市内交通行程记录与事由说明",
        "rules": [
            {"attach_key": "trip_record", "attach_name": "行程记录"},
            {"attach_key": "purpose", "attach_name": "事由说明"},
        ],
    },
    {
        "code": "entertainment",
        "name": "业务招待",
        "category": "招待",
        "description": "参与人名单、招待事由、接待审批表",
        "rules": [
            {"attach_key": "guest_list", "attach_name": "参与人名单"},
            {"attach_key": "purpose", "attach_name": "招待事由"},
            {"attach_key": "approval", "attach_name": "接待审批表"},
        ],
    },
    {
        "code": "office",
        "name": "办公",
        "category": "办公",
        "description": "发票与明细清单（品名 5 项以上时）",
        "rules": [
            {"attach_key": "invoice", "attach_name": "发票", "require_upload": True},
            {"attach_key": "detail_list", "attach_name": "明细清单"},
        ],
    },
    {
        "code": "meeting",
        "name": "会议",
        "category": "会议",
        "description": "会议通知及日程、签到表、会议审批、费用明细",
        "rules": [
            {"attach_key": "meeting_notice", "attach_name": "会议通知及日程"},
            {"attach_key": "signin_sheet", "attach_name": "签到表"},
            {"attach_key": "meeting_approval", "attach_name": "会议审批"},
            {"attach_key": "expense_detail", "attach_name": "费用明细"},
        ],
    },
    {
        "code": "training",
        "name": "培训",
        "category": "培训",
        "description": "培训通知、签到表或结业证明、缴费收据",
        "rules": [
            {"attach_key": "training_notice", "attach_name": "培训通知"},
            {"attach_key": "certificate", "attach_name": "签到表/结业证明"},
            {"attach_key": "receipt", "attach_name": "缴费收据"},
        ],
    },
    {
        "code": "purchase",
        "name": "采购",
        "category": "采购",
        "description": "采购申请、合同（超额度）、验收单",
        "rules": [
            {"attach_key": "purchase_request", "attach_name": "采购申请"},
            {"attach_key": "contract", "attach_name": "合同"},
            {"attach_key": "acceptance", "attach_name": "验收单"},
        ],
    },
    {
        "code": "telecom",
        "name": "通讯",
        "category": "通讯",
        "description": "账单与号码归属证明",
        "rules": [
            {"attach_key": "bill", "attach_name": "账单"},
            {"attach_key": "phone_ownership", "attach_name": "号码归属证明"},
        ],
    },
]


def seed_templates(db: Session, company_id: int) -> list[ExpenseType]:
    existing = {
        t.code: t
        for t in db.query(ExpenseType).filter_by(company_id=company_id).all()
    }
    result: list[ExpenseType] = []
    for tpl in TEMPLATES:
        et = existing.get(tpl["code"])
        if et is None:
            et = ExpenseType(
                company_id=company_id,
                code=tpl["code"],
                name=tpl["name"],
                category=tpl["category"],
                description=tpl["description"],
                enabled=True,
            )
            db.add(et)
            db.flush()
            for r in tpl["rules"]:
                db.add(
                    AttachmentRule(
                        expense_type_id=et.id,
                        attach_key=r["attach_key"],
                        attach_name=r["attach_name"],
                        min_count=r.get("min_count", 1),
                        allow_later=r.get("allow_later", False),
                        require_upload=r.get("require_upload", False),
                        depends_on=r.get("depends_on", "none"),
                    )
                )
        result.append(et)
    db.commit()
    return result
