from app.models import AttachmentRule, Company, ExpenseType


def test_company_and_type_roundtrip(db):
    c = Company(name="测试公司", slug="test-co", portal_token="tok123", settings={})
    db.add(c)
    db.commit()
    db.refresh(c)
    et = ExpenseType(
        company_id=c.id, code="travel", name="差旅", category="差旅", enabled=True
    )
    db.add(et)
    db.commit()
    r = AttachmentRule(
        expense_type_id=et.id,
        attach_key="hotel_invoice",
        attach_name="住宿发票",
        min_count=1,
        allow_later=False,
        require_upload=False,
        depends_on="nights",
    )
    db.add(r)
    db.commit()
    assert et.company_id == c.id
    assert r.depends_on == "nights"
    assert c.settings == {}


def test_check_defaults(db):
    from app.models import Check

    c = Company(name="C2", slug="c2", portal_token="t2", settings={})
    db.add(c)
    db.commit()
    ch = Check(
        company_id=c.id,
        employee_name="张伟",
        dept="销售",
        scene="individual",
        invoice_type="digital",
        amount_cents=128000,
        trip_days=4,
        hotel_nights=3,
        people_count=1,
        status="draft",
        review_status="none",
    )
    db.add(ch)
    db.commit()
    db.refresh(ch)
    assert ch.ticket_no is None
    assert ch.amount_cents == 128000
