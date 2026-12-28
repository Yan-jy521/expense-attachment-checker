import uuid

from fastapi.testclient import TestClient

from app.main import app
from app.models import Company
from app.services.seed import seed_templates

client = TestClient(app)


def setup_company(db):
    suffix = uuid.uuid4().hex[:8]
    c = Company(
        name="D",
        slug=f"d-{suffix}",
        portal_token=f"tok-d-{suffix}",
        settings={
            "hotel_limit_cents": 48000,
            "entertainment_limit_cents": 15000,
            "days_check_enabled": True,
        },
    )
    db.add(c)
    db.commit()
    seed_templates(db, c.id)
    return c


def test_invalid_token_404():
    assert client.get("/api/portal/nope").status_code == 404


def test_create_and_evaluate(db):
    c = setup_company(db)
    token = c.portal_token
    assert client.get(f"/api/portal/{token}").json()["company_name"] == "D"
    r = client.post(
        f"/api/portal/{token}/checks",
        json={
            "employee_name": "张伟",
            "dept": "销售",
            "invoice_type": "digital",
            "amount_cents": 128000,
            "trip_days": 4,
            "hotel_nights": 3,
            "people": 1,
            "expense_type_codes": ["travel"],
        },
    )
    assert r.status_code == 200
    cid = r.json()["check_id"]
    access = r.json()["access_token"]
    ev = client.post(f"/api/checks/{cid}/evaluate?access={access}")
    assert ev.status_code == 200
    body = ev.json()
    assert any(m["attach_key"] == "hotel_invoice" for m in body["missing"])
    assert body["status"] == "draft"


def test_mark_items_then_pass(db):
    c = setup_company(db)
    token = c.portal_token
    types = client.get(f"/api/portal/{token}").json()["expense_types"]
    cid = client.post(
        f"/api/portal/{token}/checks",
        json={
            "employee_name": "李雷",
            "dept": "研发",
            "amount_cents": 30000,
            "trip_days": 1,
            "hotel_nights": 0,
            "people": 2,
            "expense_type_codes": ["traffic"],
        },
    ).json()
    access = cid["access_token"]
    cid = cid["check_id"]
    tid = [t["id"] for t in types if t["code"] == "traffic"][0]
    r = client.post(
        f"/api/checks/{cid}/items?access={access}",
        json={
            "items": [
                {"expense_type_id": tid, "attach_key": "trip_record", "present_count": 1},
                {"expense_type_id": tid, "attach_key": "purpose", "present_count": 1},
            ]
        },
    )
    assert r.status_code == 200
    ev = client.post(f"/api/checks/{cid}/evaluate?access={access}").json()
    assert ev["status"] == "passed"
