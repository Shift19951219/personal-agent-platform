from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from models.database import get_db
from models.learning import Learning
from models.user import User
from routes.auth import get_current_user
from config import UPLOAD_DIR
import uuid, os

router = APIRouter(prefix="/api/learnings", tags=["learnings"])

class LearningCreate(BaseModel):
    title: str = Field(..., min_length=1)
    content: str = ""
    category: str = "other"
    source_url: str = ""
    tags: List[str] = []

class LearningUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    category: Optional[str] = None
    source_url: Optional[str] = None
    time_spent_minutes: Optional[int] = None
    status: Optional[str] = None
    tags: Optional[List[str]] = None

@router.get("")
async def list_learnings(category: Optional[str] = None, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    q = select(Learning).where(Learning.user_id == user.id).order_by(Learning.created_at.desc())
    if category:
        q = q.where(Learning.category == category)
    result = await db.execute(q)
    return result.scalars().all()

@router.post("")
async def create_learning(
    title: str = Form(...),
    content: str = Form(""),
    category: str = Form("other"),
    source_url: str = Form(""),
    tags: str = Form(""),
    file: UploadFile = File(None),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    tag_list = [t.strip() for t in tags.split(",") if t.strip()] if tags else []
    file_path = ""
    if file and file.filename:
        os.makedirs(UPLOAD_DIR, exist_ok=True)
        file_path = os.path.join(UPLOAD_DIR, f"{uuid.uuid4()}_{file.filename}")
        content_bytes = await file.read()
        with open(file_path, "wb") as f:
            f.write(content_bytes)
    learning = Learning(id=str(uuid.uuid4()), title=title, content=content,
                        category=category, source_url=source_url, tags=tag_list,
                        file_path=file_path, user_id=user.id,
                        created_at=datetime.utcnow(), updated_at=datetime.utcnow())
    db.add(learning)
    await db.commit()
    await db.refresh(learning)
    return learning

@router.put("/{learning_id}")
async def update_learning(learning_id: str, data: LearningUpdate, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    q = select(Learning).where(Learning.id == learning_id, Learning.user_id == user.id)
    result = await db.execute(q)
    learning = result.scalar_one_or_none()
    if not learning:
        raise HTTPException(status_code=404, detail="Not found")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(learning, k, v)
    learning.updated_at = datetime.utcnow()
    await db.commit()
    await db.refresh(learning)
    return learning

@router.delete("/{learning_id}")
async def delete_learning(learning_id: str, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    q = select(Learning).where(Learning.id == learning_id, Learning.user_id == user.id)
    result = await db.execute(q)
    learning = result.scalar_one_or_none()
    if not learning:
        raise HTTPException(status_code=404, detail="Not found")
    if learning.file_path and os.path.exists(learning.file_path):
        os.remove(learning.file_path)
    await db.delete(learning)
    await db.commit()
    return {"ok": True}

@router.get("/stats/summary")
async def learning_stats(db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    total = (await db.execute(select(func.count(Learning.id)).where(Learning.user_id == user.id))).scalar()
    done = (await db.execute(select(func.count(Learning.id)).where(Learning.user_id == user.id, Learning.status == "done"))).scalar()
    total_time = (await db.execute(select(func.sum(Learning.time_spent_minutes)).where(Learning.user_id == user.id))).scalar() or 0
    return {"total": total, "done": done, "total_minutes": total_time}
