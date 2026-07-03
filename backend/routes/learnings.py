from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from models.database import get_db
from models.learning import Learning
import uuid

router = APIRouter(prefix="/api/learnings", tags=["learnings"])

class LearningCreate(BaseModel):
    title: str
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
async def list_learnings(category: Optional[str] = None, db: AsyncSession = Depends(get_db)):
    q = select(Learning).order_by(Learning.created_at.desc())
    if category:
        q = q.where(Learning.category == category)
    result = await db.execute(q)
    return result.scalars().all()

@router.post("")
async def create_learning(data: LearningCreate, db: AsyncSession = Depends(get_db)):
    learning = Learning(id=str(uuid.uuid4()), title=data.title, content=data.content,
                        category=data.category, source_url=data.source_url, tags=data.tags,
                        created_at=datetime.utcnow(), updated_at=datetime.utcnow())
    db.add(learning)
    await db.commit()
    await db.refresh(learning)
    return learning

@router.put("/{learning_id}")
async def update_learning(learning_id: str, data: LearningUpdate, db: AsyncSession = Depends(get_db)):
    q = select(Learning).where(Learning.id == learning_id)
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
async def delete_learning(learning_id: str, db: AsyncSession = Depends(get_db)):
    q = select(Learning).where(Learning.id == learning_id)
    result = await db.execute(q)
    learning = result.scalar_one_or_none()
    if not learning:
        raise HTTPException(status_code=404, detail="Not found")
    await db.delete(learning)
    await db.commit()
    return {"ok": True}

@router.get("/stats/summary")
async def learning_stats(db: AsyncSession = Depends(get_db)):
    total_r = await db.execute(select(func.count(Learning.id)))
    total = total_r.scalar()
    done_r = await db.execute(select(func.count(Learning.id)).where(Learning.status == "done"))
    done = done_r.scalar()
    total_time_r = await db.execute(select(func.sum(Learning.time_spent_minutes)))
    total_time = total_time_r.scalar() or 0
    return {"total": total, "done": done, "total_minutes": total_time}
