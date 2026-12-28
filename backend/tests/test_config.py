import uuid

from fastapi.testclient import TestClient

from app.main import app
from app.models import Company, ExpenseType, User
from app.security import hash_password
from app.services.seed import TEMPLATES, seed_templates

client = TestClient(app)


def login(db):
    suffix = uuid.uuid4().hex[:8]
    c = Company(
        name="B", slug=f"b-{suffix}", portal_token=f"tok-b-{suffix}", settings={}
    )
    db.add(c)
    db.commit()
    db.add(
        User(
            company_id=c.id,
            username=f"fin-{suffix}",
            password_hash=hash_password("pw"),
        )
    )
    db.commit()
    seed_templates(db, c.id)
    client.post("/api/auth/login", json={"username": f"fin-{suffix}", "password": "pw"})
    return c


def test_seed_creates_eight_types_idempotent(db):
    suffix = uuid.uuid4().hex[:8]
    c = Company(
        name="C", slug=f"c-{suffix}", portal_token=f"tok-c-{suffix}", settings={}
    )
    db.add(c)
    db.commit()
    seed_templates(db, c.id)
    seed_templates(db, c.id)
    rows = db.query(ExpenseType).filter_by(company_id=c.id).all()
    assert len(rows) == 8
    assert {r.code for r in rows} == {t["code"] for t in TEMPLATES}


def test_update_settings(db):
    login(db)
    r = client.put(
        "/api/admin/settings",
        json={
            "hotel_limit_cents": 48000,
            "meal_limit_cents": 5000,
            "entertainment_limit_cents": 15000,
            "days_check_enabled": True,
        },
    )
    assert r.status_code == 200
    assert client.get("/api/admin/settings").json()["hotel_limit_cents"] == 48000


def test_rule_depends_on_validation(db):
    login(db)
    types = client.get("/api/admin/expense-types").json()
    tid = types[0]["id"]
    bad = client.put(
        f"/api/admin/expense-types/{tid}/rules",
        json=[
            {
                "attach_key": "x",
                "attach_name": "x",
                "min_count": 1,
                "allow_later": False,
                "require_upload": False,
                "depends_on": "weird",
            }
        ],
    )
    assert bad.status_code == 422

def test_portal_link_includes_lan_url(db):
    c = login(db)
    body = client.get("/api/admin/portal-link").json()
    assert body["url"] == f"/p/{c.portal_token}"
    assert "lan_url" in body
    if body["lan_url"]:
        assert body["lan_url"].startswith("http://")
        assert body["lan_url"].endswith(body["url"])


def test_company_name_editable(db):
    c = login(db)
    assert client.get("/api/admin/settings").json()["company_name"] == "B"

    r = client.put("/api/admin/settings", json={"name": "  某某科技有限公司  "})
    assert r.status_code == 200
    assert r.json()["company_name"] == "某某科技有限公司"

    db.refresh(c)
    assert c.name == "某某科技有限公司"
    portal = client.get(f"/api/portal/{c.portal_token}").json()
    assert portal["company_name"] == "某某科技有限公司"

    empty = client.put("/api/admin/settings", json={"name": "   "})
    assert empty.status_code == 422