import secrets

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import get_current_user
from app.models import Company, User
from app.schemas import LoginIn, RegisterIn
from app.security import hash_password, verify_password
from app.services.seed import seed_templates

router = APIRouter(prefix="/api/auth", tags=["auth"])


def _payload(user: User) -> dict:
    return {"id": user.id, "username": user.username, "company_id": user.company_id}


def _validate_credentials(username: str, password: str) -> tuple[str, str]:
    name = username.strip()
    if not (2 <= len(name) <= 30):
        raise HTTPException(status_code=400, detail="用户名需为 2–30 个字符")
    if any(ch.isspace() for ch in name):
        raise HTTPException(status_code=400, detail="用户名不能包含空格")
    if not (6 <= len(password) <= 64) or len(password.encode("utf-8")) > 72:
        raise HTTPException(status_code=400, detail="密码需为 6–64 位")
    return name, password


@router.post("/login")
def login(payload: LoginIn, request: Request, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == payload.username).first()
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    request.session["user_id"] = user.id
    return _payload(user)


@router.post("/register", status_code=201)
def register(payload: RegisterIn, request: Request, db: Session = Depends(get_db)):
    name, password = _validate_credentials(payload.username, payload.password)
    if db.query(User).filter(User.username == name).first() is not None:
        raise HTTPException(status_code=409, detail="用户名已被注册")
    company = db.query(Company).order_by(Company.id).first()
    if company is None:
        company = Company(
            name="我的公司",
            slug=f"company-{secrets.token_hex(4)}",
            portal_token=f"tok-{secrets.token_hex(8)}",
            settings={},
        )
        db.add(company)
        db.flush()
        seed_templates(db, company.id)
    user = User(
        company_id=company.id,
        username=name,
        password_hash=hash_password(password),
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="用户名已被注册")
    db.refresh(user)
    request.session["user_id"] = user.id
    return _payload(user)


@router.post("/logout")
def logout(request: Request):
    request.session.clear()
    return {"ok": True}


@router.get("/me")
def me(user: User = Depends(get_current_user)):
    return _payload(user)
