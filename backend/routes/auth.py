from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, func
from pydantic import BaseModel
from datetime import datetime, timedelta
from models.database import get_db
from models.user import User
from models.session import Session
from models.task import Task
from models.learning import Learning
from models.document import Document
from models.report import Report
from models.goal import Goal
from config import SESSION_COOKIE, SESSION_MAX_AGE_DAYS
import uuid, secrets, bcrypt

router = APIRouter(prefix="/api/auth", tags=["auth"])

class AuthRequest(BaseModel):
    username: str
    password: str

class UserOut(BaseModel):
    id: str
    username: str
    role: str = "user"

    class Config:
        from_attributes = True


def hash_password(pw: str) -> str:
    return bcrypt.hashpw(pw.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(pw: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(pw.encode("utf-8"), hashed.encode("utf-8"))
    except ValueError:
        return False


async def create_session(db: AsyncSession, user_id: str) -> str:
    token = secrets.token_urlsafe(48)
    sess = Session(
        id=str(uuid.uuid4()),
        user_id=user_id,
        token=token,
        expires_at=datetime.utcnow() + timedelta(days=SESSION_MAX_AGE_DAYS),
    )
    db.add(sess)
    await db.commit()
    return token


def set_session_cookie(response: Response, token: str):
    response.set_cookie(
        SESSION_COOKIE, token,
        httponly=True, samesite="lax",
        max_age=SESSION_MAX_AGE_DAYS * 24 * 3600,
    )


async def claim_orphan_data(db: AsyncSession, user_id: str):
    for model in (Task, Learning, Document, Report, Goal):
        await db.execute(update(model).where(model.user_id.is_(None)).values(user_id=user_id))
    await db.commit()


async def get_current_user(request: Request, db: AsyncSession = Depends(get_db)) -> User:
    token = request.cookies.get(SESSION_COOKIE)
    if not token:
        raise HTTPException(status_code=401, detail="未登录")
    result = await db.execute(select(Session).where(Session.token == token))
    sess = result.scalar_one_or_none()
    if not sess or sess.expires_at < datetime.utcnow():
        raise HTTPException(status_code=401, detail="会话已过期")
    result = await db.execute(select(User).where(User.id == sess.user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=401, detail="用户不存在")
    return user


@router.post("/register", response_model=UserOut)
async def register(data: AuthRequest, response: Response, db: AsyncSession = Depends(get_db)):
    username = data.username.strip()
    if len(username) < 2:
        raise HTTPException(status_code=400, detail="用户名至少 2 个字符")
    if len(data.password) < 4:
        raise HTTPException(status_code=400, detail="密码至少 4 个字符")
    exists = await db.execute(select(User).where(User.username == username))
    if exists.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="用户名已存在")
    user_count = (await db.execute(select(func.count(User.id)))).scalar()
    role = "admin" if user_count == 0 else "user"
    user = User(id=str(uuid.uuid4()), username=username, password_hash=hash_password(data.password), role=role)
    db.add(user)
    await db.commit()
    await db.refresh(user)
    if user_count == 0:
        await claim_orphan_data(db, user.id)
    token = await create_session(db, user.id)
    set_session_cookie(response, token)
    return user


@router.post("/login", response_model=UserOut)
async def login(data: AuthRequest, response: Response, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.username == data.username.strip()))
    user = result.scalar_one_or_none()
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    token = await create_session(db, user.id)
    set_session_cookie(response, token)
    return user


@router.post("/logout")
async def logout(request: Request, response: Response, db: AsyncSession = Depends(get_db)):
    token = request.cookies.get(SESSION_COOKIE)
    if token:
        result = await db.execute(select(Session).where(Session.token == token))
        sess = result.scalar_one_or_none()
        if sess:
            await db.delete(sess)
            await db.commit()
    response.delete_cookie(SESSION_COOKIE)
    return {"ok": True}


@router.get("/me", response_model=UserOut)
async def me(user: User = Depends(get_current_user)):
    return user
