import hashlib
import os
import re
import secrets
from dataclasses import dataclass
from datetime import timedelta

from argon2 import PasswordHasher
from argon2.exceptions import VerificationError
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, Field, field_validator
from redis import Redis
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.database import Audit, Login, Member, User, Workspace, database, utcnow

router = APIRouter(prefix="/api/v1")
ph = PasswordHasher()
COOKIE = "usi_session"
redis_conn = Redis.from_url(
    os.environ.get("REDIS_URL", "redis://localhost:6398/0"),
    socket_connect_timeout=3,
    socket_timeout=5,
)
DUMMY = ph.hash(secrets.token_urlsafe(32))


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def throttle(key, limit, seconds=60):
    with redis_conn.pipeline() as pipe:
        pipe.incr("usi:limit:" + key)
        pipe.expire("usi:limit:" + key, seconds, nx=True)
        count, _ = pipe.execute()
    if count > limit:
        raise HTTPException(
            429, "So‘rovlar ko‘payib ketdi. Birozdan keyin urinib ko‘ring."
        )


class Credentials(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=8, max_length=128)

    @field_validator("email")
    @classmethod
    def email_format(cls, v):
        v = v.strip().lower()
        if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", v):
            raise ValueError("Email manzilini tekshiring")
        return v


class Registration(Credentials):
    @field_validator("name", "workspace", mode="before")
    @classmethod
    def trim_names(cls, value):
        return value.strip() if isinstance(value, str) else value

    name: str = Field(min_length=1, max_length=80)
    workspace: str = Field(min_length=1, max_length=80)


class Recovery(Credentials):
    recovery_code: str = Field(min_length=16, max_length=96)


@dataclass
class Access:
    user: User
    workspace: Workspace
    role: str
    login: Login


def access(request: Request, db: Session = Depends(database)):
    token = request.cookies.get(COOKIE, "")
    login = db.get(Login, digest(token)) if token else None
    if not login or login.expires_at <= utcnow():
        raise HTTPException(401, "Hisobga kiring.")
    member = db.get(Member, (login.user_id, login.workspace_id))
    if not member:
        raise HTTPException(403, "Ish maydoniga ruxsat yo‘q.")
    if request.method not in {"GET", "HEAD", "OPTIONS"} and not secrets.compare_digest(
        request.headers.get("x-csrf-token", ""), login.csrf
    ):
        raise HTTPException(403, "Sessiyani yangilang.")
    return Access(
        db.get(User, login.user_id),
        db.get(Workspace, login.workspace_id),
        member.role,
        login,
    )


def writer(a: Access = Depends(access)):
    if a.role not in {"owner", "analyst"}:
        raise HTTPException(403, "Tahlil uchun analyst huquqi kerak.")
    return a


def owner(a: Access = Depends(access)):
    if a.role != "owner":
        raise HTTPException(403, "Bu amalni workspace egasi bajaradi.")
    return a


def audit(db, a, action, rid=None):
    db.add(
        Audit(
            workspace_id=a.workspace.id,
            user_id=a.user.id,
            action=action,
            resource_id=rid,
        )
    )


def info(a, db):
    spaces = db.execute(
        select(Workspace, Member.role)
        .join(Member, Member.workspace_id == Workspace.id)
        .where(Member.user_id == a.user.id)
    ).all()
    return dict(
        user=dict(
            id=a.user.id,
            name=a.user.name,
            email="" if a.user.is_demo else a.user.email,
            is_demo=a.user.is_demo,
        ),
        workspace=dict(
            id=a.workspace.id,
            name=a.workspace.name,
            retention_days=a.workspace.retention_days,
        ),
        role=a.role,
        csrf=a.login.csrf,
        workspaces=[dict(id=w.id, name=w.name, role=r) for w, r in spaces],
    )


def start_session(user, workspace, role, response, request, db):
    token = secrets.token_urlsafe(40)
    login = Login(
        token_hash=digest(token),
        csrf=secrets.token_urlsafe(32),
        user_id=user.id,
        workspace_id=workspace.id,
        expires_at=utcnow() + timedelta(days=1 if user.is_demo else 14),
    )
    db.add(login)
    db.commit()
    response.set_cookie(
        COOKIE,
        token,
        httponly=True,
        secure=os.getenv("SECURE_COOKIES") == "1" or request.url.scheme == "https",
        samesite="lax",
        max_age=(1 if user.is_demo else 14) * 86400,
        path="/",
    )
    return info(Access(user, workspace, role, login), db)


def create_user(email, password, name, workspace, db, demo=False):
    recovery = secrets.token_urlsafe(24)
    user = User(
        email=email,
        password_hash=ph.hash(password),
        name=name.strip(),
        recovery_hash=digest(recovery),
        is_demo=demo,
    )
    ws = Workspace(name=workspace.strip(), retention_days=1 if demo else 90)
    db.add_all([user, ws])
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Bu email allaqachon ro‘yxatdan o‘tgan.")
    db.add(Member(user_id=user.id, workspace_id=ws.id, role="owner"))
    return user, ws, recovery


@router.post("/auth/register", status_code=201)
def register(
    data: Registration,
    request: Request,
    response: Response,
    db: Session = Depends(database),
):
    throttle("register:" + request.client.host, 15, 3600)
    u, w, recovery = create_user(
        data.email, data.password, data.name, data.workspace, db
    )
    return start_session(u, w, "owner", response, request, db) | {
        "recovery_code": recovery
    }


@router.post("/auth/demo", status_code=201)
def demo(request: Request, response: Response, db: Session = Depends(database)):
    throttle("demo:" + request.client.host, 24, 3600)
    u, w, _ = create_user(
        secrets.token_hex(12) + "@demo.invalid",
        secrets.token_urlsafe(30),
        "Mehmon",
        "Demo maydoni",
        db,
        True,
    )
    import csv
    from backend.app.database import ROOT
    from backend.app.jobs import prediction
    from ml.src.inference import predictor

    with (ROOT / "frontend/public/namuna.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    for row, result in zip(rows, predictor().predict([r["matn"] for r in rows])):
        db.add(prediction(w.id, row["matn"], row["domen"], result, is_demo=True))
    return start_session(u, w, "owner", response, request, db)


@router.post("/auth/login")
def login(
    data: Credentials,
    request: Request,
    response: Response,
    db: Session = Depends(database),
):
    throttle("login:" + request.client.host, 30, 300)
    throttle("account:" + digest(data.email), 15, 300)
    user = db.scalar(select(User).where(User.email == data.email))
    try:
        ph.verify(user.password_hash if user else DUMMY, data.password)
    except VerificationError:
        raise HTTPException(401, "Email yoki parol xato.")
    if not user:
        raise HTTPException(401, "Email yoki parol xato.")
    m = db.scalars(
        select(Member).where(Member.user_id == user.id).order_by(Member.workspace_id)
    ).first()
    return start_session(
        user, db.get(Workspace, m.workspace_id), m.role, response, request, db
    )


@router.post("/auth/reset")
def reset(data: Recovery, request: Request, db: Session = Depends(database)):
    throttle("reset:" + request.client.host, 8, 900)
    u = db.scalar(select(User).where(User.email == data.email).with_for_update())
    if not u or not secrets.compare_digest(u.recovery_hash, digest(data.recovery_code)):
        raise HTTPException(400, "Tiklash ma’lumotlari mos emas.")
    recovery = secrets.token_urlsafe(24)
    u.password_hash = ph.hash(data.password)
    u.recovery_hash = digest(recovery)
    db.execute(delete(Login).where(Login.user_id == u.id))
    db.commit()
    return {"recovery_code": recovery}


@router.get("/me")
def me(a: Access = Depends(access), db: Session = Depends(database)):
    return info(a, db)


@router.post("/auth/logout")
def logout(
    response: Response, a: Access = Depends(access), db: Session = Depends(database)
):
    db.delete(a.login)
    db.commit()
    response.delete_cookie(COOKIE, path="/")
    return {"ok": True}


class SpaceInput(BaseModel):
    @field_validator("name", mode="before")
    @classmethod
    def trim_name(cls, value):
        return value.strip() if isinstance(value, str) else value

    name: str = Field(min_length=1, max_length=80)


class SpaceSettings(SpaceInput):
    retention_days: int = Field(ge=1, le=365)


class MemberInput(BaseModel):
    email: str = Field(max_length=254)
    role: str = Field(pattern="^(analyst|viewer)$")


@router.post("/workspaces")
def new_space(
    data: SpaceInput, a: Access = Depends(access), db: Session = Depends(database)
):
    w = Workspace(name=data.name.strip())
    db.add(w)
    db.flush()
    db.add(Member(workspace_id=w.id, user_id=a.user.id, role="owner"))
    a.login.workspace_id = w.id
    db.commit()
    return info(Access(a.user, w, "owner", a.login), db)


@router.post("/workspaces/{wid}/activate")
def activate(wid: str, a: Access = Depends(access), db: Session = Depends(database)):
    m = db.get(Member, (a.user.id, wid))
    if not m:
        raise HTTPException(404, "Workspace topilmadi.")
    a.login.workspace_id = wid
    db.commit()
    return info(Access(a.user, db.get(Workspace, wid), m.role, a.login), db)


@router.patch("/workspace")
def settings(
    data: SpaceSettings, a: Access = Depends(owner), db: Session = Depends(database)
):
    a.workspace.name = data.name.strip()
    a.workspace.retention_days = data.retention_days
    audit(db, a, "settings.update")
    db.commit()
    return info(a, db)


@router.get("/members")
def members(a: Access = Depends(access), db: Session = Depends(database)):
    return [
        dict(id=u.id, name=u.name, email="" if u.is_demo else u.email, role=r)
        for u, r in db.execute(
            select(User, Member.role)
            .join(Member, Member.user_id == User.id)
            .where(Member.workspace_id == a.workspace.id)
        )
    ]


@router.post("/members")
def add_member(
    data: MemberInput, a: Access = Depends(owner), db: Session = Depends(database)
):
    u = db.scalar(
        select(User).where(
            User.email == data.email.strip().lower(), User.is_demo == False
        )
    )
    if not u:
        raise HTTPException(404, "Avval foydalanuvchi hisob ochishi kerak.")
    m = db.get(Member, (u.id, a.workspace.id))
    if m and m.role == "owner":
        raise HTTPException(409, "Workspace egasining roli saqlanadi.")
    if m:
        m.role = data.role
    else:
        db.add(Member(user_id=u.id, workspace_id=a.workspace.id, role=data.role))
    audit(db, a, "member.update", u.id)
    db.commit()
    return {"ok": True}


@router.patch("/me")
def profile(
    data: SpaceInput, a: Access = Depends(access), db: Session = Depends(database)
):
    a.user.name = data.name.strip()
    db.commit()
    return info(a, db)


class DeleteAccount(BaseModel):
    password: str = Field(max_length=128)


@router.post("/auth/delete")
def delete_account(
    data: DeleteAccount,
    response: Response,
    a: Access = Depends(access),
    db: Session = Depends(database),
):
    if not a.user.is_demo:
        try:
            ph.verify(a.user.password_hash, data.password)
        except VerificationError:
            raise HTTPException(403, "Parol mos emas.")
    for wid in db.scalars(
        select(Member.workspace_id).where(
            Member.user_id == a.user.id, Member.role == "owner"
        )
    ):
        db.execute(delete(Workspace).where(Workspace.id == wid))
    db.delete(a.user)
    db.commit()
    response.delete_cookie(COOKIE, path="/")
    return {"ok": True}


@router.delete("/members/{uid}")
def remove_member(
    uid: str, a: Access = Depends(owner), db: Session = Depends(database)
):
    m = db.get(Member, (uid, a.workspace.id))
    if not m or m.role == "owner":
        raise HTTPException(409, "Bu a’zoni olib tashlab bo‘lmaydi.")
    db.delete(m)
    db.execute(
        delete(Login).where(Login.workspace_id == a.workspace.id, Login.user_id == uid)
    )
    audit(db, a, "member.remove", uid)
    db.commit()
    return {"ok": True}
