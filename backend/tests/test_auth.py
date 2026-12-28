import uuid

from fastapi.testclient import TestClient

from app.main import app
from app.models import Company, User
from app.security import hash_password

client = TestClient(app)


def make_user(db):
    suffix = uuid.uuid4().hex[:8]
    c = Company(
        name="A公司", slug=f"a-{suffix}", portal_token=f"tok-{suffix}", settings={}
    )
    db.add(c)
    db.commit()
    u = User(
        company_id=c.id,
        username=f"caiwu-{suffix}",
        password_hash=hash_password("s3cret"),
    )
    db.add(u)
    db.commit()
    return u


def test_login_wrong_password(db):
    u = make_user(db)
    r = client.post("/api/auth/login", json={"username": u.username, "password": "bad"})
    assert r.status_code == 401


def test_login_and_me(db):
    u = make_user(db)
    r = client.post(
        "/api/auth/login", json={"username": u.username, "password": "s3cret"}
    )
    assert r.status_code == 200 and r.json()["username"] == u.username
    assert client.get("/api/auth/me").json()["username"] == u.username


def test_me_requires_login():
    client.cookies.clear()
    assert client.get("/api/auth/me").status_code == 401


def ensure_company(db):
    company = db.query(Company).order_by(Company.id).first()
    if company is None:
        suffix = uuid.uuid4().hex[:8]
        company = Company(
            name="R公司", slug=f"r-{suffix}", portal_token=f"tok-r-{suffix}", settings={}
        )
        db.add(company)
        db.commit()
    return company


def test_register_creates_user_in_existing_company_and_logs_in(db):
    company = ensure_company(db)
    suffix = uuid.uuid4().hex[:8]
    c = TestClient(app)
    r = c.post(
        "/api/auth/register",
        json={"username": f"new-{suffix}", "password": "s3cretpw"},
    )
    assert r.status_code == 201
    body = r.json()
    assert body["username"] == f"new-{suffix}"
    assert body["company_id"] == company.id
    db.expire_all()
    user = db.query(User).filter_by(username=f"new-{suffix}").first()
    assert user is not None
    assert user.company_id == company.id
    assert user.password_hash != "s3cretpw"
    assert c.get("/api/auth/me").json()["username"] == f"new-{suffix}"


def test_register_duplicate_username_conflict(db):
    ensure_company(db)
    suffix = uuid.uuid4().hex[:8]
    c = TestClient(app)
    payload = {"username": f"dup-{suffix}", "password": "s3cretpw"}
    assert c.post("/api/auth/register", json=payload).status_code == 201
    r = c.post("/api/auth/register", json=payload)
    assert r.status_code == 409
    assert r.json()["detail"] == "用户名已被注册"


def test_register_validates_username_and_password(db):
    ensure_company(db)
    c = TestClient(app)
    assert (
        c.post(
            "/api/auth/register", json={"username": " ", "password": "s3cretpw"}
        ).status_code
        == 400
    )
    assert (
        c.post(
            "/api/auth/register", json={"username": "a", "password": "s3cretpw"}
        ).status_code
        == 400
    )
    assert (
        c.post(
            "/api/auth/register",
            json={"username": "bad space name", "password": "s3cretpw"},
        ).status_code
        == 400
    )
    assert (
        c.post(
            "/api/auth/register",
            json={"username": f"valid-{uuid.uuid4().hex[:6]}", "password": "123"},
        ).status_code
        == 400
    )
