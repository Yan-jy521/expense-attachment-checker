import uuid

from fastapi.testclient import TestClient

from app.main import app
from app.models import Check, Company
from app.services.tickets import new_ticket_no

client = TestClient(app)


def test_ticket_no_format_and_entropy():
    nos = {new_ticket_no() for _ in range(200)}
    assert len(nos) == 200
    assert all(n.startswith("T-") and len(n) == 8 for n in nos)


def test_issue_is_idempotent(db):
    suffix = uuid.uuid4().hex[:8]
    c = Company(name="E", slug=f"e-{suffix}", portal_token=f"tok-e-{suffix}", settings={})
    db.add(c)
    db.commit()
    ch = Check(
        company_id=c.id,
        employee_name="李",
        dept="研发",
        amount_cents=1000,
        status="passed",
        review_status="none",
    )
    db.add(ch)
    db.commit()
    r1 = client.post(f"/api/checks/{ch.id}/issue?access={ch.access_token}")
    r2 = client.post(f"/api/checks/{ch.id}/issue?access={ch.access_token}")
    assert r1.status_code == 200 and r2.status_code == 200
    assert r1.json()["ticket_no"] == r2.json()["ticket_no"]
    assert client.get(f"/api/tickets/{r1.json()['ticket_no']}").status_code == 200


def test_ticket_snapshot_has_verify_code_and_note(db):
    from app.services.tickets import verify_code

    suffix = uuid.uuid4().hex[:8]
    c = Company(name="F", slug=f"f-{suffix}", portal_token=f"tok-f-{suffix}", settings={})
    db.add(c)
    db.commit()
    ch = Check(
        company_id=c.id,
        employee_name="王",
        amount_cents=5000,
        note="客户拜访",
        status="passed",
        review_status="none",
    )
    db.add(ch)
    db.commit()
    no = client.post(f"/api/checks/{ch.id}/issue?access={ch.access_token}").json()["ticket_no"]
    body = client.get(f"/api/tickets/{no}").json()
    assert body["verify_code"] == verify_code(no, c.id)
    assert len(body["verify_code"]) == 6
    assert body["note"] == "客户拜访"
