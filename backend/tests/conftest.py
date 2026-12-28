import os
import uuid

TEST_URL = os.getenv(
    "TEST_DATABASE_URL",
    "mysql+pymysql://app:app@127.0.0.1:3308/expense_test?charset=utf8mb4",
)

# 测试期间 API 与 fixture 必须落在同一个测试库
os.environ["DATABASE_URL"] = TEST_URL

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402

from app.db import Base  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Company, User  # noqa: E402
from app.security import hash_password  # noqa: E402
from app.services.seed import seed_templates  # noqa: E402


@pytest.fixture(scope="session")
def engine():
    e = create_engine(TEST_URL, pool_pre_ping=True, isolation_level="READ COMMITTED")
    Base.metadata.drop_all(e)
    Base.metadata.create_all(e)
    yield e
    Base.metadata.drop_all(e)


@pytest.fixture
def db(engine):
    Session = sessionmaker(bind=engine)
    s = Session()
    yield s
    s.rollback()
    s.close()


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture
def client_admin(db):
    suffix = uuid.uuid4().hex[:8]
    company = Company(
        name="F",
        slug=f"f-{suffix}",
        portal_token=f"tok-f-{suffix}",
        settings={},
    )
    db.add(company)
    db.commit()
    db.add(
        User(
            company_id=company.id,
            username=f"fin-{suffix}",
            password_hash=hash_password("pw"),
        )
    )
    db.commit()
    seed_templates(db, company.id)
    c = TestClient(app)
    resp = c.post(
        "/api/auth/login", json={"username": f"fin-{suffix}", "password": "pw"}
    )
    assert resp.status_code == 200
    c.company_id = company.id
    return c
