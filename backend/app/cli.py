import argparse
import secrets

from sqlalchemy.orm import Session

from app.db import SessionLocal
from app.models import Company, User
from app.security import hash_password
from app.services.seed import seed_templates

DEMO_SETTINGS = {
    "hotel_limit_cents": 48000,
    "meal_limit_cents": 5000,
    "entertainment_limit_cents": 20000,
    "days_check_enabled": True,
}


def seed_demo(db: Session) -> tuple[Company, User]:
    company = db.query(Company).filter_by(slug="demo").first()
    if company is None:
        company = Company(
            name="演示公司",
            slug="demo",
            portal_token=f"tok-demo-{secrets.token_hex(4)}",
            settings=dict(DEMO_SETTINGS),
        )
        db.add(company)
        db.flush()
    user = db.query(User).filter_by(username="demo").first()
    if user is None:
        user = User(
            company_id=company.id,
            username="demo",
            password_hash=hash_password("demo123"),
        )
        db.add(user)
    seed_templates(db, company.id)
    db.commit()
    return company, user


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="python -m app.cli")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("seed-demo", help="写入演示公司、财务账号与 8 类模板")
    args = parser.parse_args(argv)

    db = SessionLocal()
    try:
        if args.cmd == "seed-demo":
            company, user = seed_demo(db)
            print(f"公司：{company.name}")
            print(f"财务账号：{user.username} / demo123")
            print(f"员工自查链接：/p/{company.portal_token}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
