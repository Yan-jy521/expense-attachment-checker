from fastapi.testclient import TestClient

from app.main import app
from app.models import Check

client = TestClient(app)


def test_review_marks_status(client_admin, db):
    ch = Check(
        company_id=client_admin.company_id,
        employee_name="王",
        dept="市场",
        amount_cents=5000,
        status="passed",
        review_status="none",
    )
    db.add(ch)
    db.commit()
    r = client_admin.post(
        f"/api/admin/checks/{ch.id}/review",
        json={"review_status": "returned", "reason": "缺行程单"},
    )
    assert r.status_code == 200
    db.refresh(ch)
    assert ch.review_status == "returned"


def test_stats_counts(client_admin, db):
    r = client_admin.get("/api/admin/stats?days=7")
    assert r.status_code == 200 and "top_missing" in r.json()


def test_stats_ticket_compare(client_admin, db):
    company_id = client_admin.company_id
    db.add_all(
        [
            Check(company_id=company_id, employee_name="A", ticket_no="T-AAAAAA",
                  status="passed", review_status="approved"),
            Check(company_id=company_id, employee_name="B", ticket_no="T-BBBBBB",
                  status="passed", review_status="returned"),
            Check(company_id=company_id, employee_name="C", ticket_no=None,
                  status="draft", review_status="returned"),
            Check(company_id=company_id, employee_name="D", ticket_no=None,
                  status="draft", review_status="none"),
        ]
    )
    db.commit()
    body = client_admin.get("/api/admin/stats?days=7").json()
    cmp = body["ticket_compare"]
    assert cmp["with_ticket"]["total"] == 2 and cmp["with_ticket"]["returned"] == 1
    assert cmp["with_ticket"]["rate"] == 0.5
    assert cmp["without_ticket"]["total"] == 1 and cmp["without_ticket"]["returned"] == 1
    assert cmp["without_ticket"]["rate"] == 1.0


def test_review_rejects_unknown_status(client_admin, db):
    ch = Check(
        company_id=client_admin.company_id,
        employee_name="赵",
        dept="财务",
        amount_cents=100,
        status="draft",
        review_status="none",
    )
    db.add(ch)
    db.commit()
    r = client_admin.post(
        f"/api/admin/checks/{ch.id}/review", json={"review_status": "whatever"}
    )
    assert r.status_code == 422
